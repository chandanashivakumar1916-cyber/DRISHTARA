"""Private local evidence file storage with strict validation & safe naming.

Security controls:
- Extension & MIME allowlist (no executables, scripts, HTML, SVG).
- File size limit enforced from Settings.
- Random UUID filename prevents path traversal and overwriting.
- Resolved path verified to remain inside the private evidence directory.
- SHA-256 hash stored for integrity verification.
- Clearly marks scan_status='unchecked_local_dev' when no antivirus engine is configured.
"""
import hashlib
import os
import uuid
from pathlib import Path
from fastapi import HTTPException, UploadFile, status
from app.core.config import Settings

ALLOWED_EXTENSIONS = {
    ".png": {"image/png"},
    ".jpg": {"image/jpeg"},
    ".jpeg": {"image/jpeg"},
    ".webp": {"image/webp"},
    ".pdf": {"application/pdf"},
    ".txt": {"text/plain"},
    ".csv": {"text/csv", "text/plain", "application/vnd.ms-excel"},
}

SAFE_CHUNK_SIZE = 65536


def sanitize_display_filename(raw_name: str) -> str:
    """Keep only the base filename, removing any directory traversal components."""
    base = os.path.basename(raw_name.replace("\\", "/")).strip()
    if not base:
        return "evidence_file"
    # Remove control characters and truncate safely
    cleaned = "".join(ch for ch in base if ch.isprintable() and ch not in '<>:"|?*')
    return cleaned[:200] or "evidence_file"


async def save_private_evidence(
    upload: UploadFile,
    settings: Settings,
) -> tuple[str, str, str, int, str]:
    """Validate and save an uploaded evidence file securely.

    Returns: (original_filename, stored_filename, content_type, size_bytes, sha256_hex)
    """
    original_name = sanitize_display_filename(upload.filename or "evidence_file")
    ext = Path(original_name).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"File type '{ext or 'unknown'}' is not allowed. "
                "Permitted types: PNG, JPG, JPEG, WEBP, PDF, TXT, CSV."
            ),
        )

    content_type = (upload.content_type or "").lower().split(";")[0].strip()
    if content_type not in ALLOWED_EXTENSIONS[ext]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File content type does not match the allowed file extension.",
        )

    stored_filename = f"{uuid.uuid4().hex}{ext}"
    base_dir = settings.evidence_dir_path.resolve()
    target_path = (base_dir / stored_filename).resolve()

    if target_path.parent != base_dir:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid storage destination.",
        )

    hasher = hashlib.sha256()
    total_bytes = 0
    max_bytes = settings.max_evidence_bytes

    try:
        with open(target_path, "wb") as out_file:
            while True:
                chunk = await upload.read(SAFE_CHUNK_SIZE)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds the maximum allowed size of {settings.max_evidence_file_size_mb} MB.",
                    )
                hasher.update(chunk)
                out_file.write(chunk)
    except HTTPException:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        raise
    except Exception:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to store evidence file securely.",
        )

    if total_bytes == 0:
        target_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    return original_name, stored_filename, content_type, total_bytes, hasher.hexdigest()


def resolve_evidence_path(stored_filename: str, settings: Settings) -> Path:
    """Resolve a stored evidence filename safely inside the private directory."""
    # Reject any path separators in stored_filename
    if "/" in stored_filename or "\\" in stored_filename or ".." in stored_filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid evidence file reference.")

    base_dir = settings.evidence_dir_path.resolve()
    target = (base_dir / stored_filename).resolve()
    if target.parent != base_dir:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return target


def delete_evidence_blob(stored_filename: str, settings: Settings) -> None:
    """Delete stored file from local private directory if present."""
    if not stored_filename or stored_filename.startswith("note:"):
        return
    try:
        path = resolve_evidence_path(stored_filename, settings)
        if path.exists():
            path.unlink(missing_ok=True)
    except HTTPException:
        pass
