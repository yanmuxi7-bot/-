from dataclasses import dataclass
from email.parser import BytesParser
from email.policy import default

from fastapi import Request, status

from app.core.errors import AppError


@dataclass(frozen=True)
class ParsedUploadFile:
    filename: str
    content_type: str | None
    content: bytes


@dataclass(frozen=True)
class ParsedImageUpload:
    file: ParsedUploadFile
    filename: str | None
    auto_ocr: bool | None = None
    auto_analyze: bool | None = None
    auto_prompt: bool | None = None
    auto_tag: bool | None = None


def _parse_bool(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "on"}


async def parse_image_upload_request(request: Request) -> ParsedImageUpload:
    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type:
        raise AppError("Expected multipart/form-data", status_code=status.HTTP_400_BAD_REQUEST)

    body = await request.body()
    message = BytesParser(policy=default).parsebytes(
        b"Content-Type: "
        + content_type.encode("utf-8")
        + b"\r\nMIME-Version: 1.0\r\n\r\n"
        + body
    )

    if not message.is_multipart():
        raise AppError("Invalid multipart/form-data body", status_code=status.HTTP_400_BAD_REQUEST)

    uploaded_file: ParsedUploadFile | None = None
    filename_override: str | None = None
    auto_ocr: bool | None = None
    auto_analyze: bool | None = None
    auto_prompt: bool | None = None
    auto_tag: bool | None = None

    for part in message.iter_parts():
        field_name = part.get_param("name", header="content-disposition")
        if not field_name:
            continue

        if field_name == "file":
            filename = part.get_filename()
            payload = part.get_payload(decode=True) or b""
            if not filename or not payload:
                raise AppError("Image file is required", status_code=status.HTTP_400_BAD_REQUEST)
            uploaded_file = ParsedUploadFile(
                filename=filename,
                content_type=part.get_content_type(),
                content=payload,
            )

        if field_name == "filename":
            value = part.get_content()
            if isinstance(value, str):
                filename_override = value.strip() or None

        if field_name in {"auto_ocr", "auto_analyze", "auto_prompt", "auto_tag"}:
            value = part.get_content()
            if isinstance(value, str):
                parsed_value = _parse_bool(value)
                if field_name == "auto_ocr":
                    auto_ocr = parsed_value
                if field_name == "auto_analyze":
                    auto_analyze = parsed_value
                if field_name == "auto_prompt":
                    auto_prompt = parsed_value
                if field_name == "auto_tag":
                    auto_tag = parsed_value

    if uploaded_file is None:
        raise AppError("Image file is required", status_code=status.HTTP_400_BAD_REQUEST)

    return ParsedImageUpload(
        file=uploaded_file,
        filename=filename_override,
        auto_ocr=auto_ocr,
        auto_analyze=auto_analyze,
        auto_prompt=auto_prompt,
        auto_tag=auto_tag,
    )
