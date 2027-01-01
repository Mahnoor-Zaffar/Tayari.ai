"""Tests for EvaluationService: the report payload and the evaluator's inputs."""

from __future__ import annotations

import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from evaluation.types import DimensionScore, EvaluationResult
from features.reports.repository import EvaluationRepository
from features.reports.service import EvaluationService

INTERVIEW_ID = uuid.uuid4()
USER_ID = uuid.uuid4()
SUBMISSION = {"source_code": "print(1)", "test_results": [{"passed": True}], "compiler_output": "", "execution_ms": 5}


def _result(**overrides) -> EvaluationResult:
    values = {
        "interview_id": str(INTERVIEW_ID),
        "interview_type": "coding",
        "overall_score": 2.5,
        "overall_score_100": 50.0,
        "hire_verdict": "lean-no-hire",
        "dimensions": [DimensionScore(key="correctness", label="Correctness", score=2.5, evidence="Missed a case")],
        "strengths": ["Clear"],
        "improvements": ["Edge cases"],
        "recommendations": [],
        "confidence": 0.8,
    }
    return EvaluationResult(**{**values, **overrides})


def _stored(result: EvaluationResult) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        interview_id=INTERVIEW_ID,
        overall_score=result.overall_score,
        hire_verdict=result.hire_verdict,
        dimension_scores={d.key: {"score": d.score, "evidence": d.evidence} for d in result.dimensions},
        question_scores=None,
        strengths=result.strengths,
        improvements=result.improvements,
        status=result.status,
        created_at=None,
    )


def _service(interview_type: str = "coding", stored=None) -> tuple[EvaluationService, MagicMock]:
    eval_repo = MagicMock()
    eval_repo.get_evaluation = AsyncMock(return_value=stored)
    eval_repo.get_latest_submission = AsyncMock(return_value=SUBMISSION)
    eval_repo.create_evaluation = AsyncMock(return_value=SimpleNamespace(id=uuid.uuid4()))
    interview = SimpleNamespace(
        type=interview_type, company="Acme", role="Engineer", experience_level="junior", language=None, transcript=[]
    )
    interview_repo = MagicMock()
    interview_repo.get_interview_by_id = AsyncMock(return_value=interview)
    pipeline = MagicMock()
    pipeline.evaluate = AsyncMock(return_value=_result())
    return EvaluationService(eval_repo, interview_repo, pipeline), pipeline


@pytest.mark.asyncio
async def test_stored_evaluation_has_the_same_shape_as_a_fresh_one():
    """Regression: a stored report returned dimensions as a dict and crashed the page."""
    fresh_service, _ = _service()
    fresh = await fresh_service.evaluate_interview(INTERVIEW_ID, USER_ID)
    stored_service, _ = _service(stored=_stored(_result()))
    stored = await stored_service.get_evaluation(INTERVIEW_ID, USER_ID)

    assert stored is not None
    assert stored["dimensions"] == fresh["dimensions"]
    assert stored["overall_score_100"] == fresh["overall_score_100"]
    assert stored["status"] == fresh["status"] == "completed"
    assert stored["recommendations"]
    assert fresh.keys() - {"confidence"} <= stored.keys()


@pytest.mark.asyncio
@pytest.mark.parametrize(("interview_type", "expected"), [("coding", SUBMISSION), ("behavioral", None)])
async def test_coding_evaluation_receives_the_submitted_code(interview_type, expected):
    service, pipeline = _service(interview_type)
    await service.evaluate_interview(INTERVIEW_ID, USER_ID)
    assert pipeline.evaluate.await_args.kwargs["code_submission"] == expected


@pytest.mark.asyncio
async def test_failed_evaluation_is_stored_as_failed_without_a_score():
    session = MagicMock(flush=AsyncMock(), refresh=AsyncMock())
    row = await EvaluationRepository(session).create_evaluation(
        _result(status="failed", dimensions=[], hire_verdict="error", overall_score=0.0)
    )
    assert row.status == "failed"
    assert row.overall_score is None
