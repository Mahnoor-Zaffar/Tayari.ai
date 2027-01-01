"""Code execution service — orchestrates the execution pipeline."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from uuid import UUID

from ai.code_review import get_code_review_service
from core.errors import NotFoundError
from features.code.repository import CodeRepository
from features.code.schemas import RunCodeResponse
from judge.judge import judge_test_cases
from judge.logger import log_execution
from judge.queue import ExecutionQueue
from judge.registry import get_language, get_supported_languages
from judge.sandbox import Sandbox, SandboxResult


class CodeExecutionService:
    """Service for code execution and submission management."""

    def __init__(self, repo: CodeRepository, queue: ExecutionQueue) -> None:
        self._repo = repo
        self._queue = queue

    async def run_code(
        self,
        language: str,
        source_code: str,
        test_input: str = "",
    ) -> RunCodeResponse:
        """Execute code once and return the result.

        Used for the "Run" button during development — no persistence.
        """
        config = get_language(language)
        if config is None:
            raise ValueError(f"Unsupported language: {language}")

        async with self._queue.concurrency_semaphore:
            result = await Sandbox.run(
                source_code=source_code,
                language=language,
                test_input=test_input,
                file_extension=config.file_extension,
                run_command=config.run_command,
                compile_command=config.compile_command,
                time_limit_s=config.timeout_s,
                memory_limit_mb=config.memory_limit_mb,
            )

        return RunCodeResponse(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.exit_code,
            execution_ms=result.execution_ms,
            timed_out=result.timed_out,
        )

    async def submit_code(
        self,
        interview_id: UUID,
        user_id: UUID,
        language: str,
        source_code: str,
        test_inputs: list[str] | None = None,
        problem_id: UUID | None = None,
    ) -> dict:
        """Submit code for the full test suite.

        Persists the submission, runs each test case, and returns results.
        When ``problem_id`` is provided, the problem's test cases (including
        hidden ones) are used instead of ``test_inputs``.
        """
        config = get_language(language)
        if config is None:
            raise ValueError(f"Unsupported language: {language}")

        # Ownership check: only the interview owner may attach a submission.
        # A missing interview and another user's interview are indistinguishable
        # (both 404) so we don't leak which interviews exist.
        owns_interview = await self._repo.interview_belongs_to(interview_id, user_id)
        if not owns_interview:
            raise NotFoundError("Interview not found")

        problem_test_cases: list[dict] | None = None
        if problem_id is not None:
            problem = await self._repo.get_problem(problem_id)
            if problem is None:
                raise ValueError("Unknown problem")
            problem_test_cases = problem.test_cases or []
            if not problem_test_cases:
                raise ValueError("Problem has no test cases")

        submission_id = uuid.uuid4()
        await self._repo.create_submission(
            {
                "id": submission_id,
                "interview_id": interview_id,
                "user_id": user_id,
                "problem_id": problem_id,
                "language": language,
                "source_code": source_code,
                "status": "running",
            }
        )

        log_execution(str(submission_id), language, "started")
        if problem_test_cases is not None:
            test_inputs = [tc["input"] for tc in problem_test_cases]
        else:
            test_inputs = test_inputs or [""]

        results: list[SandboxResult] = []
        compiler_output = ""

        for i, test_input in enumerate(test_inputs):
            async with self._queue.concurrency_semaphore:
                result = await Sandbox.run(
                    source_code=source_code,
                    language=language,
                    test_input=test_input,
                    file_extension=config.file_extension,
                    run_command=config.run_command,
                    compile_command=config.compile_command,
                    time_limit_s=config.timeout_s,
                    memory_limit_mb=config.memory_limit_mb,
                )
            results.append(result)
            if i == 0 and result.stderr:
                compiler_output = result.stderr

        # Judge test results
        if problem_test_cases is not None:
            test_case_dicts = [
                {
                    "id": tc["id"],
                    "input": tc["input"],
                    "expected_output": tc["expected_output"],
                    "is_hidden": tc.get("is_hidden", False),
                }
                for tc in problem_test_cases
            ]
        else:
            test_case_dicts = [
                {"id": str(i), "input": ti, "expected_output": "", "is_hidden": False}
                for i, ti in enumerate(test_inputs)
            ]
        actual_outputs = {tc["id"]: results[i].stdout for i, tc in enumerate(test_case_dicts)}

        judged = judge_test_cases(test_case_dicts, actual_outputs)

        status = "completed"
        total_ms = sum(r.execution_ms for r in results)
        stderr = "\n".join(r.stderr for r in results if r.stderr).strip()

        await self._repo.update_submission(
            submission_id,
            {
                "status": status,
                "test_results": judged["results"],
                "passed_count": judged["overall_passed"],
                "total_count": judged["overall_total"],
                "execution_ms": total_ms,
                "stdout": "\n".join(r.stdout for r in results if r.stdout).strip(),
                "stderr": stderr or None,
                "compiler_output": compiler_output or None,
                "completed_at": datetime.now(UTC),
            },
        )

        log_execution(str(submission_id), language, "completed", execution_ms=total_ms)

        # Auto-trigger AI code review
        await self._generate_code_review(submission_id, language, source_code, judged["results"])

        return {
            "submission_id": str(submission_id),
            "status": status,
            "language": language,
            "passed_count": judged["overall_passed"],
            "total_count": judged["overall_total"],
            "test_results": [
                {
                    "passed": r["passed"],
                    "is_hidden": r["is_hidden"],
                    "actual_output": r.get("actual_output"),
                }
                for r in judged["results"]
            ],
            "execution_ms": total_ms,
            "compiler_output": compiler_output or None,
        }

    async def _generate_code_review(
        self,
        submission_id: UUID,
        language: str,
        source_code: str,
        test_results: list[dict],
    ) -> None:
        """Generate and persist an AI code review for a completed submission."""
        try:
            review_service = get_code_review_service()
            review = await review_service.generate_review(
                source_code=source_code,
                language=language,
                test_results=test_results,
            )
            if review and review.get("overall_score") is not None:
                await self._repo.create_code_review(
                    {
                        "submission_id": submission_id,
                        "interview_id": None,
                        "overall_score": review["overall_score"],
                        "dimensions": review.get("dimensions", {}),
                        "strengths": review.get("strengths", []),
                        "improvements": review.get("improvements", []),
                        "line_comments": [],
                        "raw_review": str(review),
                        "model_used": "gpt-4o",
                        "status": "completed",
                    }
                )
                log_execution(str(submission_id), language, "review_generated")
        except Exception as exc:
            log_execution(str(submission_id), language, "review_failed", error=str(exc))

    async def get_submission_result(self, submission_id: UUID, user_id: UUID) -> dict | None:
        submission = await self._repo.get_submission(submission_id, user_id)
        if submission is None:
            return None
        return {
            "submission_id": str(submission.id),
            "status": submission.status,
            "language": submission.language,
            "passed_count": submission.passed_count,
            "total_count": submission.total_count,
            "execution_ms": submission.execution_ms,
            "test_results": [
                {
                    "passed": tr.get("passed", False),
                    "is_hidden": tr.get("is_hidden", False),
                    "actual_output": tr.get("actual_output"),
                }
                for tr in (submission.test_results or [])
            ],
            "compiler_output": submission.compiler_output,
            "stdout": submission.stdout,
            "stderr": submission.stderr,
            "created_at": submission.created_at,
            "completed_at": submission.completed_at,
        }

    def get_languages(self) -> list[dict]:
        return get_supported_languages()

    async def list_problems(self) -> list[dict]:
        problems = await self._repo.list_problems()
        return [{"id": str(p.id), "slug": p.slug, "title": p.title, "difficulty": p.difficulty} for p in problems]

    async def get_problem(self, problem_id: UUID) -> dict | None:
        problem = await self._repo.get_problem(problem_id)
        if problem is None:
            return None
        test_cases = problem.test_cases or []
        return {
            "id": str(problem.id),
            "slug": problem.slug,
            "title": problem.title,
            "difficulty": problem.difficulty,
            "description": problem.description,
            "examples": problem.examples or [],
            "constraints": problem.constraints or [],
            "test_cases": [
                {
                    "id": tc["id"],
                    "input": tc["input"],
                    "expected_output": tc["expected_output"],
                }
                for tc in test_cases
                if not tc.get("is_hidden", False)
            ],
            "total_test_count": len(test_cases),
            "hidden_test_count": sum(1 for tc in test_cases if tc.get("is_hidden", False)),
        }
