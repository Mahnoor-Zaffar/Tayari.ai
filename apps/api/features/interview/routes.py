"""Interview API routes.

All business logic is delegated to ``InterviewService`` — routes contain
no business logic, only HTTP wiring.

Endpoints:
    POST   /interviews                       — Create interview from setup wizard
    GET    /interviews/options                — Return all selectable options
    POST   /interviews/upload-resume          — Upload resume metadata
    GET    /interviews/resumes/{resume_id}/file  — Download resume file
    POST   /interviews/upload-job-description    — Upload JD (text or file)
    GET    /interviews/job-descriptions/{jd_id}/file — Download JD file
    POST   /interviews/device-check           — Validate device capabilities
    GET    /interviews                        — List user's interviews
    GET    /interviews/{interview_id}         — Fetch single interview
"""

from __future__ import annotations

import hashlib
import mimetypes
import re
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import Response
from pydantic import ValidationError as PydanticValidationError

from core.errors import NotFoundError, ValidationError, success_response
from features.auth.guard import CurrentUser, get_current_user
from features.interview.dependencies import get_interview_service
from features.interview.schemas import (
    MAX_UPLOAD_SIZE,
    CreateInterviewRequest,
    CreateTemplateRequest,
    DeviceCheckRequest,
    UploadJobDescriptionRequest,
    UploadResumeRequest,
)
from features.interview.service import InterviewService

router = APIRouter(tags=["interviews"])

_CRLF_RE = re.compile(r"[\r\n\0\x00-\x1f]")
_DISPOSITION_NAME_RE = re.compile(r'["\\;]')


async def _read_upload(upload: UploadFile) -> bytes:
    """Read at most ``MAX_UPLOAD_SIZE`` bytes, rejecting empty/oversize files."""
    content = await upload.read(MAX_UPLOAD_SIZE + 1)
    if not content:
        raise ValidationError("Uploaded file is empty")
    if len(content) > MAX_UPLOAD_SIZE:
        raise ValidationError("File exceeds 5MB limit")
    return content


def _upload_mime(upload: UploadFile) -> str:
    return upload.content_type or mimetypes.guess_type(upload.filename or "")[0] or "application/octet-stream"


def _upload_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _validation_message(exc: PydanticValidationError) -> str:
    errors = exc.errors()
    return str(errors[0].get("msg", "Invalid upload")) if errors else "Invalid upload"


def _safe_disposition_filename(filename: str) -> str:
    """Strip CRLF / control chars / quotes from a filename used in a header.

    Prevents header injection (CRLF) and malformed ``Content-Disposition``
    values when the original filename is attacker-controlled.
    """
    return _CRLF_RE.sub("", _DISPOSITION_NAME_RE.sub("", filename or "download"))


# ── Create ──────────────────────────────────────────────────────────────────


@router.post(
    "/interviews",
    status_code=201,
    summary="Create interview configuration",
    description="Create a new interview from the setup wizard configuration.",
)
async def create_interview(
    request: CreateInterviewRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.create_interview(
        current_user.id,
        request,
        is_admin="admin" in current_user.roles,
    )
    return success_response(result.model_dump(mode="json"))


# ── Templates ────────────────────────────────────────────────────────────────


@router.post(
    "/interviews/templates",
    status_code=201,
    summary="Save configuration as template",
    description="Save the current interview configuration as a reusable template.",
)
async def create_template(
    request: CreateTemplateRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.create_user_template(current_user.id, request)
    return success_response(result.model_dump(mode="json"))


@router.get(
    "/interviews/templates",
    summary="List user templates",
    description="Return all templates saved by the authenticated user, newest first.",
)
async def list_templates(
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    templates = await service.list_user_templates(current_user.id)
    return success_response({"templates": [t.model_dump(mode="json") for t in templates]})


@router.get(
    "/interviews/templates/{template_id}",
    summary="Get a user template",
    description="Fetch a single template by ID.",
)
async def get_template(
    template_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.get_user_template(template_id, current_user.id)
    return success_response(result.model_dump(mode="json"))


@router.delete(
    "/interviews/templates/{template_id}",
    status_code=204,
    summary="Delete a user template",
    description="Delete a user-saved template.",
)
async def delete_template(
    template_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> None:
    await service.delete_user_template(template_id, current_user.id)


# ── Options ─────────────────────────────────────────────────────────────────


@router.get(
    "/interviews/options",
    summary="Get interview setup options",
    description="Return companies, roles, languages, frameworks, experience levels, durations, "
    "difficulties, and interview types for the setup wizard.",
)
async def get_interview_options(
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.get_options()
    return success_response(result.model_dump(mode="json"))


# ── Upload Resume ────────────────────────────────────────────────────────────


@router.post(
    "/interviews/upload-resume",
    status_code=201,
    summary="Upload resume",
    description="Validate, store, and parse a PDF or DOCX resume.  De-duplicates by content hash.",
)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    content = await _read_upload(file)
    try:
        request = UploadResumeRequest(
            original_filename=file.filename or "resume",
            mime_type=_upload_mime(file),
            file_size=len(content),
            file_hash=_upload_hash(content),
            content=content,
        )
    except PydanticValidationError as exc:
        raise ValidationError(_validation_message(exc)) from exc
    result = await service.upload_resume(current_user.id, request)
    return success_response(result.model_dump(mode="json"))


# ── Download Resume ──────────────────────────────────────────────────────────


@router.get(
    "/interviews/resumes/{resume_id}/file",
    summary="Download resume file",
    description="Retrieve the uploaded resume file content. Returns the file as-is with its original MIME type.",
)
async def download_resume_file(
    resume_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> Response:
    resume = await service.get_resume_file(current_user.id, resume_id)
    if resume is None:
        raise NotFoundError("Resume not found")
    content, mime_type, filename = resume
    return Response(
        content=content,
        media_type=mime_type,
        headers={"Content-Disposition": f'attachment; filename="{_safe_disposition_filename(filename)}"'},
    )


# ── Parse Resume ──────────────────────────────────────────────────────────────


@router.post(
    "/interviews/{resume_id}/parse",
    summary="Parse resume and extract skills",
    description="Extract skills, experience, and technologies from an uploaded resume.",
)
async def parse_resume(
    resume_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.parse_resume(current_user.id, resume_id)
    return success_response(result.model_dump(mode="json"))


# ── Upload Job Description ──────────────────────────────────────────────────
@router.post(
    "/interviews/upload-job-description",
    status_code=201,
    summary="Upload job description",
    description="Accept raw text, PDF, TXT, or DOCX job description.  Stores parsed content.",
)
async def upload_job_description(
    source: str = Form("text"),
    raw_text: str | None = Form(None),
    file: UploadFile | None = File(None),
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    try:
        if source == "file":
            if file is None:
                raise ValidationError("A file is required when source is 'file'.")
            content = await _read_upload(file)
            request = UploadJobDescriptionRequest(
                source="file",
                original_filename=file.filename or "job-description",
                mime_type=_upload_mime(file),
                file_size=len(content),
                file_hash=_upload_hash(content),
                content=content,
            )
        else:
            request = UploadJobDescriptionRequest(source="text", raw_text=raw_text)
    except PydanticValidationError as exc:
        raise ValidationError(_validation_message(exc)) from exc
    result = await service.upload_job_description(current_user.id, request)
    return success_response(result.model_dump(mode="json"))


# ── Download Job Description ─────────────────────────────────────────────────


@router.get(
    "/interviews/job-descriptions/{jd_id}/file",
    summary="Download job description file",
    description="Retrieve the uploaded JD file content. Returns the file as-is with its original MIME type.",
)
async def download_jd_file(
    jd_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> Response:
    jd_data = await service.get_jd_file(current_user.id, jd_id)
    if jd_data is None:
        raise NotFoundError("Job description not found")
    content, mime_type, filename = jd_data
    return Response(
        content=content,
        media_type=mime_type,
        headers={"Content-Disposition": f'attachment; filename="{_safe_disposition_filename(filename)}"'},
    )


# ── Analyze Job Description ──────────────────────────────────────────────────


@router.post(
    "/interviews/job-descriptions/{jd_id}/analyze",
    summary="Analyze job description",
    description="Extract skills, technologies, and requirements from a job description.",
)
async def analyze_job_description(
    jd_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.analyze_job_description(current_user.id, jd_id)
    return success_response(result.model_dump(mode="json"))


# ── Device Check ────────────────────────────────────────────────────────────


@router.post(
    "/interviews/device-check",
    summary="Validate device compatibility",
    description="Validate microphone, camera, speaker, and browser support for interviews.",
)
async def device_check(
    request: DeviceCheckRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.device_check(request)
    return success_response(result.model_dump(mode="json"))


# ── Difficulty Estimate ─────────────────────────────────────────────────────


@router.get(
    "/interviews/difficulty-estimate",
    summary="Estimate interview difficulty",
    description="Return a rule-based difficulty estimate for the given configuration parameters.",
)
async def difficulty_estimate(
    company: str,
    role: str,
    experience_level: str,
    language: str | None = None,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.estimate_difficulty(company, role, experience_level, language)
    return success_response(result.model_dump(mode="json"))


# ── Config Validation ────────────────────────────────────────────────────────


@router.post(
    "/interviews/validate",
    summary="Validate interview configuration",
    description="Check configuration completeness and consistency. Returns warnings and a readiness score.",
)
async def validate_config(
    request: CreateInterviewRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    result = await service.validate_config(
        interview_type=request.type,
        company=request.company,
        role=request.role,
        experience_level=request.experience_level,
        language=request.language,
        duration_minutes=request.duration_minutes,
    )
    return success_response(result.model_dump(mode="json"))


# ── Recent Configs ────────────────────────────────────────────────────────────


@router.get(
    "/interviews/recent",
    summary="Get recent interview configurations",
    description="Return the most recent interview configurations for one-click reuse.",
)
async def recent_configs(
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    interviews = await service.list_interviews(current_user.id, limit=5)
    return success_response({"recent": [i.model_dump(mode="json") for i in interviews]})


# ── List Interviews ─────────────────────────────────────────────────────────


@router.get(
    "/interviews",
    summary="List user interviews",
    description="Return paginated interview history for the authenticated user.",
)
async def list_interviews(
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
    limit: int = 20,
    offset: int = 0,
) -> dict:
    """List the current user's interviews."""
    interviews = await service.list_interviews(current_user.id, limit, offset)
    data = [i.model_dump(mode="json") for i in interviews]
    return success_response({"interviews": data})


# ── Get Single Interview ────────────────────────────────────────────────────


@router.get(
    "/interviews/{interview_id}",
    summary="Get interview details",
    description="Return a single interview by ID, scoped to the authenticated user.",
)
async def get_interview(
    interview_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: InterviewService = Depends(get_interview_service),
) -> dict:
    """Fetch a single interview."""
    result = await service.get_interview(interview_id, current_user.id)
    return success_response(result.model_dump(mode="json"))
