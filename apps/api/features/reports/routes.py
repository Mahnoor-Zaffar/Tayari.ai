"""Evaluation API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from core.errors import RateLimitedError, success_response
from core.rate_limit import InMemoryRateLimiter, RedisRateLimiter
from features.auth.dependencies import get_rate_limiter
from features.auth.guard import CurrentUser, get_current_user
from features.reports.dependencies import get_evaluation_service
from features.reports.service import EvaluationService

router = APIRouter(prefix="/evaluations", tags=["evaluations"])

_EVAL_RATE_MAX = 5
_EVAL_RATE_WINDOW_SECONDS = 60


@router.post("/{interview_id}", status_code=201, summary="Evaluate an interview")
async def evaluate_interview(
    interview_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: EvaluationService = Depends(get_evaluation_service),
    rate_limiter: RedisRateLimiter | InMemoryRateLimiter = Depends(get_rate_limiter),
) -> dict:
    if not await rate_limiter.check(
        f"eval:{current_user.id}",
        max_requests=_EVAL_RATE_MAX,
        window_seconds=_EVAL_RATE_WINDOW_SECONDS,
    ):
        raise RateLimitedError("Too many evaluation requests. Try again later.")
    result = await service.evaluate_interview(interview_id, current_user.id)
    return success_response(result)


@router.get("", summary="List all evaluations")
async def list_evaluations(
    current_user: CurrentUser = Depends(get_current_user),
    service: EvaluationService = Depends(get_evaluation_service),
) -> dict:
    result = await service.list_evaluations(current_user.id)
    return success_response({"evaluations": result})


@router.get("/{interview_id}", summary="Get evaluation result")
async def get_evaluation(
    interview_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: EvaluationService = Depends(get_evaluation_service),
) -> dict:
    result = await service.get_evaluation(interview_id, current_user.id)
    if result is None:
        from core.errors import NotFoundError

        raise NotFoundError("Evaluation not found")
    return success_response(result)
