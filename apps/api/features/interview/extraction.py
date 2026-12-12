"""Text extraction and content validation for resume/JD uploads.

Kept separate from the service so the parsing dependencies stay optional at
import time and the validation rules are easy to test in isolation.
"""

from __future__ import annotations

import io
from pathlib import PurePath

MAX_EXTRACTED_CHARS = 20_000

_PDF_MIME = "application/pdf"
_DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_TEXT_MIME = "text/plain"


def _suffix(filename: str) -> str:
    return PurePath(filename or "").suffix.lower()


def _is_pdf(mime_type: str, filename: str) -> bool:
    return mime_type == _PDF_MIME or _suffix(filename) == ".pdf"


def _is_docx(mime_type: str, filename: str) -> bool:
    return mime_type == _DOCX_MIME or _suffix(filename) == ".docx"


def _is_text(mime_type: str, filename: str) -> bool:
    return mime_type == _TEXT_MIME or _suffix(filename) == ".txt"


def content_matches_type(content: bytes, mime_type: str, filename: str = "") -> bool:
    """Return whether the bytes match the declared type.

    DOCX is a zip container, so the signature check is intentionally shallow;
    the extractor remains the real compatibility test.
    """
    if _is_pdf(mime_type, filename):
        return content.startswith(b"%PDF-")
    if _is_docx(mime_type, filename):
        return content.startswith(b"PK\x03\x04")
    if _is_text(mime_type, filename):
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            return False
        return True
    return True


def extract_text(content: bytes, mime_type: str, filename: str = "") -> str:
    """Extract plain text from PDF, DOCX, or plain-text content.

    Returns an empty string when the document cannot be read; callers fall
    back to the filename rather than failing the upload.
    """
    if not content:
        return ""
    try:
        if _is_pdf(mime_type, filename):
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(content))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        elif _is_docx(mime_type, filename):
            from docx import Document

            document = Document(io.BytesIO(content))
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        else:
            text = content.decode("utf-8", errors="ignore")
    except Exception:
        return ""
    return text.strip()[:MAX_EXTRACTED_CHARS]
