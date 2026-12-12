"""Document validation, active-payload scanning, and OCR/PDF extraction.

Extracted and unified from:
- CodexMonarch-Promptwar-Hackathon (active payload / magic-byte security checks)
- Sphoorthy-Hackathon-Promptwar (pdfplumber + pytesseract text extraction)
"""
from __future__ import annotations

import hashlib
import io
import os
from fastapi import HTTPException, status

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

ALLOWED_MIME_MAGIC = {
    "application/pdf": [b"%PDF-"],
    "image/png": [b"\x89PNG\r\n\x1a\n"],
    "image/jpeg": [b"\xff\xd8\xff"],
    "text/plain": [],
}

SUSPICIOUS_PAYLOAD_SIGNATURES = [
    b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*",
    b"/JavaScript",
    b"/JS ",
    b"/Launch",
    b"/OpenAction",
    b"<script",
    b"MZ\x90\x00",
    b"\x7fELF",
]


def sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename or "upload.bin")
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in base)[:120]


def validate_file_bytes(content: bytes, declared_mime: str) -> tuple[str, list[str]]:
    """Validate upload size, magic bytes, and scan for active/malicious payloads."""
    if len(content) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds maximum allowed size of 10 MB.",
        )
    if declared_mime not in ALLOWED_MIME_MAGIC:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {declared_mime}. Allowed: PDF, PNG, JPEG, TXT.",
        )
    signatures = ALLOWED_MIME_MAGIC[declared_mime]
    if signatures and not any(content.startswith(sig) for sig in signatures):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File signature does not match declared MIME type (possible spoofing).",
        )

    payload_warnings: list[str] = []
    for sig in SUSPICIOUS_PAYLOAD_SIGNATURES:
        if sig in content:
            payload_warnings.append(sig.decode("latin-1", errors="ignore"))

    return hashlib.sha256(content).hexdigest(), payload_warnings


def extract_text_from_upload(content: bytes, mime_type: str) -> tuple[str, str]:
    """Safely extract text from PDF, PNG/JPEG, or TXT bytes."""
    if mime_type == "text/plain":
        return content.decode("utf-8", errors="replace").strip(), "completed"

    if mime_type == "application/pdf":
        try:
            import pdfplumber

            text_parts: list[str] = []
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages[:15]:
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        text_parts.append(page_text)
            extracted = "\n".join(text_parts).strip()
            return extracted, "completed" if extracted else "empty_text"
        except ImportError:
            return "", "pdf_extractor_unavailable"
        except Exception:
            return "", "extraction_failed"

    if mime_type in {"image/png", "image/jpeg"}:
        try:
            from PIL import Image
            import pytesseract

            img = Image.open(io.BytesIO(content))
            img.verify()
            img = Image.open(io.BytesIO(content))
            extracted = pytesseract.image_to_string(img).strip()
            return extracted, "completed" if extracted else "empty_text"
        except ImportError:
            return "", "ocr_unavailable"
        except Exception:
            return "", "ocr_unavailable_or_failed"

    return "", "unsupported"
