"""Evaluation service — orchestrates the evaluation pipeline for interviews."""

from __future__ import annotations

import logging
from uuid import UUID

from ai.gateway import get_model_gateway
from core.errors import ConflictError
from evaluation.pipeline import EvaluationPipeline
from features.interview.repository import InterviewRepository
from features.reports.repository import EvaluationRepository

logger = logging.getLogger(__name__)


class EvaluationService:
    """Application service for interview evaluations.

    Triggers the evaluation pipeline for completed interviews.
    """

    def __init__(
        self,
        eval_repo: EvaluationRepository,
        interview_repo: InterviewRepository,
        pipeline: EvaluationPipeline | None = None,
    ) -> None:
        self._eval_repo = eval_repo
        self._interview_repo = interview_repo
        self._pipeline = pipeline or EvaluationPipeline(provider=get_model_gateway())

    async def evaluate_interview(self, interview_id: UUID, user_id: UUID) -> dict:
        """Run the full evaluation pipeline for an interview.

        Collects all data, runs the pipeline, persists results.  Returns an
        existing evaluation instead of paying for the pipeline again.
        """
        existing = await self._eval_repo.get_evaluation(interview_id, user_id)
        if existing is not None:
            if existing.status in ("pending", "running"):
                raise ConflictError("Evaluation already in progress")
            return self._serialize_evaluation(existing)

        interview = await self._interview_repo.get_interview_by_id(interview_id, user_id)
        if interview is None:
            raise ValueError("Interview not found")

        transcript = interview.transcript or []

        result = await self._pipeline.evaluate(
            interview_id=str(interview_id),
            interview_type=interview.type,
            company=interview.company,
            role=interview.role,
            experience_level=interview.experience_level,
            transcript=transcript,
            language=interview.language or "",
        )

        evaluation = await self._eval_repo.create_evaluation(result)

        return {
            "evaluation_id": str(evaluation.id),
            "interview_id": str(interview_id),
            "overall_score": result.overall_score,
            "overall_score_100": result.overall_score_100,
            "hire_verdict": result.hire_verdict,
            "dimensions": [
                {"key": d.key, "label": d.label, "score": d.score, "evidence": d.evidence} for d in result.dimensions
            ],
            "question_scores": [
                {
                    "question_index": qs.question_index,
                    "question_text": qs.question_text,
                    "answer_text": qs.answer_text,
                    "dimension_scores": [
                        {"key": ds.key, "label": ds.label, "score": ds.score, "evidence": ds.evidence}
                        for ds in qs.dimension_scores
                    ],
                    "overall_score": qs.overall_score,
                    "feedback": qs.feedback,
                }
                for qs in (result.question_scores or [])
            ],
            "strengths": result.strengths,
            "improvements": result.improvements,
            "recommendations": result.recommendations,
            "confidence": result.confidence,
        }

    async def list_evaluations(self, user_id: UUID) -> list[dict]:
        """List all evaluations for a user, with aggregated stats."""
        return await self._eval_repo.list_user_evaluations(user_id)

    async def get_evaluation(self, interview_id: UUID, user_id: UUID) -> dict | None:
        evaluation = await self._eval_repo.get_evaluation(interview_id, user_id)
        if evaluation is None:
            return None
        return self._serialize_evaluation(evaluation)

    @staticmethod
    def _serialize_evaluation(evaluation) -> dict:
        return {
            "id": str(evaluation.id),
            "evaluation_id": str(evaluation.id),
            "interview_id": str(evaluation.interview_id),
            "overall_score": evaluation.overall_score,
            "hire_verdict": evaluation.hire_verdict,
            "dimensions": evaluation.dimension_scores,
            "question_scores": evaluation.question_scores or [],
            "strengths": evaluation.strengths,
            "improvements": evaluation.improvements,
            "status": evaluation.status,
            "created_at": evaluation.created_at.isoformat() if evaluation.created_at else None,
        }
