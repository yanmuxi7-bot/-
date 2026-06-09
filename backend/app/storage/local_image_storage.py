import hashlib
import uuid
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from fastapi import status

from app.core.config import get_settings
from app.core.errors import AppError
from app.services.multipart_parser import ParsedUploadFile


ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
EXTENSION_MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


@dataclass(frozen=True)
class StoredImage:
    original_filename: str
    storage_path: str
    file_url: str
    mime_type: str
    width: int
    height: int
    size_bytes: int
    checksum: str


def _safe_extension(filename: str) -> str:
    extension = Path(filename).suffix.lower()
    if extension == ".jpg":
        return ".jpg"
    if extension in ALLOWED_IMAGE_EXTENSIONS:
        return extension
    raise AppError(
        "Only jpg, jpeg, png, and webp images are supported",
        status_code=status.HTTP_400_BAD_REQUEST,
    )


def _validate_content_type(content_type: str | None) -> str:
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise AppError(
            "Only jpg, jpeg, png, and webp images are supported",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return content_type


def _read_png_size(content: bytes) -> tuple[int, int]:
    if len(content) < 24 or content[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG")
    width = int.from_bytes(content[16:20], "big")
    height = int.from_bytes(content[20:24], "big")
    return width, height


def _read_jpeg_size(content: bytes) -> tuple[int, int]:
    if len(content) < 4 or content[:2] != b"\xff\xd8":
        raise ValueError("Invalid JPEG")

    index = 2
    sof_markers = {
        0xC0,
        0xC1,
        0xC2,
        0xC3,
        0xC5,
        0xC6,
        0xC7,
        0xC9,
        0xCA,
        0xCB,
        0xCD,
        0xCE,
        0xCF,
    }

    while index < len(content):
        while index < len(content) and content[index] == 0xFF:
            index += 1
        if index >= len(content):
            break

        marker = content[index]
        index += 1
        if marker in {0xD8, 0xD9, 0x01} or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > len(content):
            break

        segment_length = int.from_bytes(content[index : index + 2], "big")
        if segment_length < 2 or index + segment_length > len(content):
            break
        if marker in sof_markers:
            height = int.from_bytes(content[index + 3 : index + 5], "big")
            width = int.from_bytes(content[index + 5 : index + 7], "big")
            return width, height
        index += segment_length

    raise ValueError("JPEG dimensions not found")


def _read_webp_size(content: bytes) -> tuple[int, int]:
    if len(content) < 20 or content[:4] != b"RIFF" or content[8:12] != b"WEBP":
        raise ValueError("Invalid WebP")

    index = 12
    while index + 8 <= len(content):
        chunk_type = content[index : index + 4]
        chunk_size = int.from_bytes(content[index + 4 : index + 8], "little")
        chunk_data = content[index + 8 : index + 8 + chunk_size]

        if chunk_type == b"VP8X" and len(chunk_data) >= 10:
            width = int.from_bytes(chunk_data[4:7], "little") + 1
            height = int.from_bytes(chunk_data[7:10], "little") + 1
            return width, height
        if chunk_type == b"VP8 " and len(chunk_data) >= 10:
            width = int.from_bytes(chunk_data[6:8], "little") & 0x3FFF
            height = int.from_bytes(chunk_data[8:10], "little") & 0x3FFF
            return width, height
        if chunk_type == b"VP8L" and len(chunk_data) >= 5 and chunk_data[0] == 0x2F:
            bits = int.from_bytes(chunk_data[1:5], "little")
            width = (bits & 0x3FFF) + 1
            height = ((bits >> 14) & 0x3FFF) + 1
            return width, height

        index += 8 + chunk_size + (chunk_size % 2)

    raise ValueError("WebP dimensions not found")


def _detect_image(content: bytes) -> tuple[str, int, int]:
    try:
        width, height = _read_png_size(content)
        return "image/png", width, height
    except ValueError:
        pass

    try:
        width, height = _read_jpeg_size(content)
        return "image/jpeg", width, height
    except ValueError:
        pass

    try:
        width, height = _read_webp_size(content)
        return "image/webp", width, height
    except ValueError:
        pass

    raise AppError("Uploaded file is not a valid image", status_code=status.HTTP_400_BAD_REQUEST)


def _relative_static_path(project_id: UUID, filename: str) -> str:
    return f"images/{project_id}/{filename}"


def store_project_image(
    project_id: UUID,
    file: ParsedUploadFile,
    filename: str | None = None,
) -> StoredImage:
    display_filename = filename or file.filename
    extension_source = filename if filename and Path(filename).suffix else file.filename
    if not display_filename or not extension_source:
        raise AppError("Image filename is required", status_code=status.HTTP_400_BAD_REQUEST)

    extension = _safe_extension(extension_source)
    _validate_content_type(file.content_type)
    mime_type, width, height = _detect_image(file.content)
    if EXTENSION_MIME_TYPES[extension] != mime_type:
        raise AppError(
            "Image file extension does not match image content",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    stored_filename = f"{uuid.uuid4()}{extension}"

    settings = get_settings()
    storage_root = Path(settings.local_storage_path)
    project_dir = storage_root / "images" / str(project_id)
    project_dir.mkdir(parents=True, exist_ok=True)

    destination = project_dir / stored_filename
    checksum = hashlib.sha256(file.content).hexdigest()
    size_bytes = len(file.content)

    try:
        destination.write_bytes(file.content)
    except Exception as exc:
        if destination.exists():
            destination.unlink()
        raise AppError("Failed to save uploaded image", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc

    relative_path = _relative_static_path(project_id, stored_filename)
    public_base_url = settings.public_base_url.rstrip("/")
    return StoredImage(
        original_filename=display_filename,
        storage_path=str(destination),
        file_url=f"{public_base_url}/static/{relative_path}",
        mime_type=mime_type,
        width=width,
        height=height,
        size_bytes=size_bytes,
        checksum=checksum,
    )


def remove_stored_file(path: str) -> None:
    target = Path(path)
    if target.exists() and target.is_file():
        target.unlink()
