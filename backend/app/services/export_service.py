from typing import Any
from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import image_repository


PROMPT_TYPE_LABELS = {
    "text_to_image_prompt": "text_to_image_prompt",
    "video_prompt": "video_prompt",
    "creative_brief": "creative_brief",
}


def export_image(db: Session, image_id: UUID, export_format: str) -> dict[str, Any] | str:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    data = _build_export_data(image)
    normalized_format = export_format.strip().lower()
    if normalized_format == "json":
        return data
    if normalized_format == "markdown":
        return _build_markdown(data)
    raise AppError("Unsupported export format", status_code=status.HTTP_400_BAD_REQUEST)


def _build_export_data(image) -> dict[str, Any]:
    ocr_result = image.ocr_result
    analysis_result = image.analysis_result
    prompt_results = sorted(image.prompt_results, key=lambda result: result.prompt_type)
    tags = sorted(image.tags, key=lambda tag: tag.created_at)
    prompts = {
        "text_to_image_prompt": None,
        "video_prompt": None,
        "creative_brief": None,
    }
    for prompt_result in prompt_results:
        prompts[prompt_result.prompt_type] = prompt_result.content

    return {
        "image": {
            "id": str(image.id),
            "project_id": str(image.project_id),
            "filename": image.original_filename,
            "url": image.storage_path,
            "width": image.width,
            "height": image.height,
            "mime_type": image.mime_type,
            "size_bytes": image.size_bytes,
            "created_at": image.created_at.isoformat(),
        },
        "tags": [
            {
                "id": str(tag.id),
                "name": tag.name,
                "category": tag.category,
                "color": tag.color,
            }
            for tag in tags
        ],
        "ocr": (
            {
                "status": ocr_result.status,
                "text": ocr_result.text,
                "language": ocr_result.language,
                "error_message": ocr_result.error_message,
            }
            if ocr_result
            else None
        ),
        "analysis": (
            {
                "status": analysis_result.status,
                "summary": analysis_result.summary,
                "hook": analysis_result.hook,
                "selling_points": analysis_result.selling_points or [],
                "pain_points": analysis_result.pain_points or [],
                "audience": analysis_result.audience,
                "visual_elements": analysis_result.visual_elements or [],
                "copywriting": analysis_result.copywriting,
                "call_to_action": analysis_result.call_to_action,
                "error_message": analysis_result.error_message,
            }
            if analysis_result
            else None
        ),
        "prompts": prompts,
    }


def _build_markdown(data: dict[str, Any]) -> str:
    image = data["image"]
    tags = data["tags"]
    ocr = data["ocr"]
    analysis = data["analysis"]
    prompts = data["prompts"]

    lines = [
        f"# {image['filename']} 素材分析结果",
        "",
        "## 图片基础信息",
        "",
        f"- filename: {image['filename']}",
        f"- url: {image['url']}",
        f"- width: {_empty_to_missing(image['width'])}",
        f"- height: {_empty_to_missing(image['height'])}",
        f"- mime_type: {image['mime_type']}",
        f"- size_bytes: {image['size_bytes']}",
        "",
        "## 标签",
        "",
    ]

    if tags:
        lines.extend(f"- {tag['name']}" for tag in tags)
    else:
        lines.append("未生成")

    lines.extend(["", "## OCR 文案", ""])
    if ocr and ocr.get("status") == "succeeded" and ocr.get("text"):
        lines.append(ocr["text"])
    elif ocr and ocr.get("status") == "failed":
        lines.append(f"未生成：{ocr.get('error_message') or 'OCR 失败'}")
    else:
        lines.append("未生成")

    lines.extend(["", "## AI 拆解结果", ""])
    if analysis and analysis.get("status") == "succeeded":
        lines.extend(
            [
                f"- summary: {_empty_to_missing(analysis.get('summary'))}",
                f"- hook: {_empty_to_missing(analysis.get('hook'))}",
                f"- selling_points: {_list_to_markdown_inline(analysis.get('selling_points') or [])}",
                f"- pain_points: {_list_to_markdown_inline(analysis.get('pain_points') or [])}",
                f"- audience: {_empty_to_missing(analysis.get('audience'))}",
                f"- visual_elements: {_list_to_markdown_inline(analysis.get('visual_elements') or [])}",
                f"- copywriting: {_empty_to_missing(analysis.get('copywriting'))}",
                f"- call_to_action: {_empty_to_missing(analysis.get('call_to_action'))}",
            ]
        )
    elif analysis and analysis.get("status") == "failed":
        lines.append(f"未生成：{analysis.get('error_message') or 'AI 拆解失败'}")
    else:
        lines.append("未生成")

    lines.extend(["", "## Prompt 结果", ""])
    for prompt_type in PROMPT_TYPE_LABELS:
        lines.extend([f"### {prompt_type}", ""])
        content = prompts.get(prompt_type)
        if content:
            lines.extend(["```text", content, "```"])
        else:
            lines.append("未生成")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _empty_to_missing(value: Any) -> str:
    if value is None or value == "":
        return "未生成"
    return str(value)


def _list_to_markdown_inline(values: list[str]) -> str:
    if not values:
        return "未生成"
    return "、".join(values)
