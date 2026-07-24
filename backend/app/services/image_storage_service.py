import re
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MIME_TO_EXTENSION = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
CHUNK_SIZE = 1024 * 1024


@dataclass
class StoredImageFile:
    storage_path: str
    mime_type: str
    size_bytes: int


def _sanitize_filename_stem(stem: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", stem.strip().lower()).strip("-")
    return cleaned[:48] or "image"


def _detect_mime(raw: bytes) -> str | None:
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    return None


def _validate_extension(filename: str) -> str:
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported image extension. Allowed: jpg, jpeg, png, webp.",
        )
    return extension


async def save_upload_file(
    upload_file: UploadFile,
    uploads_root: Path,
    world_id: int,
    max_size_bytes: int,
) -> StoredImageFile:
    original_name = upload_file.filename or ""
    if not original_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    provided_extension = _validate_extension(original_name)
    content_type = (upload_file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported content type. Allowed: image/jpeg, image/png, image/webp.",
        )

    first_chunk = await upload_file.read(CHUNK_SIZE)
    if not first_chunk:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    detected_mime = _detect_mime(first_chunk)
    if detected_mime is None:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Uploaded file signature is not a supported image format.",
        )

    expected_extension = MIME_TO_EXTENSION[detected_mime]
    if expected_extension == ".jpg" and provided_extension not in {".jpg", ".jpeg"}:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="File extension does not match file content.",
        )
    if expected_extension != ".jpg" and provided_extension != expected_extension:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="File extension does not match file content.",
        )

    if content_type and content_type not in {detected_mime, "image/jpg"}:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Content-Type does not match file content.",
        )

    world_dir = uploads_root / f"world_{world_id}"
    world_dir.mkdir(parents=True, exist_ok=True)

    stem = _sanitize_filename_stem(Path(original_name).stem)
    extension = MIME_TO_EXTENSION[detected_mime]
    safe_filename = f"{stem}-{uuid4().hex[:12]}{extension}"
    file_path = world_dir / safe_filename

    total_size = len(first_chunk)
    if total_size > max_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds max size of {max_size_bytes} bytes.",
        )

    try:
        with file_path.open("wb") as file_handle:
            file_handle.write(first_chunk)
            while True:
                chunk = await upload_file.read(CHUNK_SIZE)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > max_size_bytes:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds max size of {max_size_bytes} bytes.",
                    )
                file_handle.write(chunk)
    except Exception:
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        raise
    finally:
        await upload_file.close()

    relative_path = file_path.relative_to(uploads_root).as_posix()
    return StoredImageFile(
        storage_path=relative_path,
        mime_type=detected_mime,
        size_bytes=total_size,
    )


def remove_upload_file(uploads_root: Path, storage_path: str) -> None:
    root = uploads_root.resolve()
    file_path = (root / storage_path).resolve()
    if root not in file_path.parents and file_path != root:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid storage path.",
        )
    if file_path.exists():
        file_path.unlink()
