import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlparse

from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.models import Image, OCRResult


class AnalysisProviderError(RuntimeError):
    def __init__(self, message: str, raw_result: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.raw_result = raw_result


@dataclass(frozen=True)
class AnalysisProviderResult:
    summary: str
    hook: str | None
    selling_points: list[str]
    pain_points: list[str]
    audience: str | None
    visual_elements: list[str]
    copywriting: str | None
    call_to_action: str | None
    language: str | None
    raw_result: dict[str, Any] | None


class AnalysisProvider(Protocol):
    def analyze(self, image: Image, ocr_result: OCRResult | None = None) -> AnalysisProviderResult:
        pass


class DummyAnalysisProvider:
    def analyze(self, image: Image, ocr_result: OCRResult | None = None) -> AnalysisProviderResult:
        size_label = (
            f"{image.width}x{image.height}"
            if image.width is not None and image.height is not None
            else "未知尺寸"
        )
        ocr_text = ocr_result.text if ocr_result and ocr_result.status == "succeeded" else None
        copywriting = ocr_text or "未提取 OCR 文案"

        raw_result = {
            "provider": "dummy",
            "image_filename": image.original_filename,
            "image_url": image.storage_path,
            "image_size": size_label,
            "ocr_text": ocr_text,
        }

        return AnalysisProviderResult(
            summary=f"这是一个买量素材，文件名为 {image.original_filename}，画面尺寸为 {size_label}，包含游戏广告视觉元素。",
            hook="用强刺激画面和明确收益点吸引用户注意",
            selling_points=["角色展示", "奖励刺激", "快速行动"],
            pain_points=["用户注意力停留时间短", "竞品素材同质化", "转化动机需要更直接"],
            audience="偏好轻决策、强反馈、即时奖励的游戏用户",
            visual_elements=["背景氛围", "核心角色", "道具奖励", "特效强化", "UI 按钮", "广告文案"],
            copywriting=copywriting,
            call_to_action="立即下载/开始游戏",
            language=ocr_result.language if ocr_result else "zh",
            raw_result=raw_result,
        )


class OpenAIAnalysisOutput(BaseModel):
    summary: str = Field(description="One-paragraph game ad creative breakdown summary.")
    hook: str = Field(description="Primary first-screen creative hook.")
    selling_points: list[str] = Field(description="Advertised game or product selling points.")
    pain_points: list[str] = Field(description="User pain points, desires, or motivations addressed.")
    audience: str = Field(description="Likely target audience.")
    visual_elements: list[str] = Field(
        description="Visible background, roles, props, effects, UI, rewards, and copy elements.",
    )
    copywriting: str = Field(description="Visible or OCR-derived ad copy.")
    call_to_action: str = Field(description="CTA shown or implied by the ad.")
    language: str = Field(description="Primary language of the ad copy.")
    raw_notes: str = Field(description="Concise notes about reusable creative structure.")


class OpenAIAnalysisProvider:
    def analyze(self, image: Image, ocr_result: OCRResult | None = None) -> AnalysisProviderResult:
        settings = get_settings()
        if not settings.openai_api_key:
            raise AnalysisProviderError("OPENAI_API_KEY is required when ANALYSIS_PROVIDER=openai")

        try:
            from openai import OpenAI
            import openai
        except ImportError as exc:
            raise AnalysisProviderError(
                "The openai package is required when ANALYSIS_PROVIDER=openai",
            ) from exc

        client = OpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_timeout_seconds,
        )
        ocr_text = ocr_result.text if ocr_result and ocr_result.status == "succeeded" else ""
        image_url = _build_image_input_url(image)
        user_text = _build_user_text(image, ocr_text)

        try:
            response = client.responses.parse(
                model=settings.openai_model,
                instructions=ANALYSIS_SYSTEM_PROMPT,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": user_text},
                            {
                                "type": "input_image",
                                "image_url": image_url,
                                "detail": settings.openai_image_detail,
                            },
                        ],
                    }
                ],
                text_format=OpenAIAnalysisOutput,
            )
        except openai.APITimeoutError as exc:
            raise AnalysisProviderError("OpenAI analysis timed out") from exc
        except openai.APIConnectionError as exc:
            raise AnalysisProviderError(f"OpenAI connection failed: {exc}") from exc
        except openai.APIStatusError as exc:
            raise AnalysisProviderError(
                f"OpenAI API returned status {exc.status_code}: {exc}",
                raw_result={
                    "provider": "openai",
                    "model": settings.openai_model,
                    "request_id": exc.request_id,
                    "status_code": exc.status_code,
                },
            ) from exc
        except Exception as exc:
            raise AnalysisProviderError(f"OpenAI analysis failed: {exc}") from exc

        parsed = response.output_parsed
        if parsed is None:
            output_text = getattr(response, "output_text", "")
            raise AnalysisProviderError(
                "OpenAI returned no structured analysis output",
                raw_result={
                    "provider": "openai",
                    "model": settings.openai_model,
                    "raw_output": output_text,
                },
            )

        raw_result = {
            "provider": "openai",
            "model": settings.openai_model,
            "request_id": getattr(response, "_request_id", None),
            "image_input": "base64_data_url" if image_url.startswith("data:") else "url",
            "image_detail": settings.openai_image_detail,
            "ocr_text": ocr_text or None,
            "raw_notes": parsed.raw_notes,
        }

        return AnalysisProviderResult(
            summary=parsed.summary,
            hook=parsed.hook,
            selling_points=parsed.selling_points,
            pain_points=parsed.pain_points,
            audience=parsed.audience,
            visual_elements=parsed.visual_elements,
            copywriting=parsed.copywriting,
            call_to_action=parsed.call_to_action,
            language=parsed.language,
            raw_result=raw_result,
        )


ANALYSIS_SYSTEM_PROMPT = """你是资深游戏买量创意分析师，专门拆解游戏广告素材。

你的任务不是普通图片描述，而是从买量投放角度分析这张素材的创意结构、视觉钩子、转化动机和可复用模板。

请结合输入图片和 OCR 文案进行判断。若 OCR 文案存在，copywriting 字段应优先基于 OCR；若 OCR 缺失或为空，可根据图片中可见文字谨慎推断。

重点分析：
- 首屏吸引点
- 视觉钩子
- 游戏或产品类型线索
- 角色、场景、道具、特效、UI、奖励、数字刺激
- 广告卖点
- 用户痛点或欲望点
- 目标受众
- 文案与 CTA
- 可复用的创意结构

要求：
- 输出必须符合结构化 schema
- 不要输出 Markdown
- 数组字段必须是字符串数组
- 不确定的信息要用审慎措辞，不要编造具体游戏名、品牌名或数据
- 语言优先使用中文
"""


def _build_user_text(image: Image, ocr_text: str) -> str:
    size_label = (
        f"{image.width}x{image.height}"
        if image.width is not None and image.height is not None
        else "未知尺寸"
    )
    return "\n".join(
        [
            "请拆解这张游戏买量广告素材。",
            f"文件名：{image.original_filename}",
            f"图片尺寸：{size_label}",
            f"MIME 类型：{image.mime_type}",
            f"OCR 文案：{ocr_text or '无 OCR 结果'}",
        ]
    )


def _build_image_input_url(image: Image) -> str:
    if image.storage_provider == "local":
        return _build_local_image_data_url(image)

    parsed = urlparse(image.storage_path)
    if parsed.scheme not in {"http", "https"}:
        raise RuntimeError("URL image must use http or https")
    return image.storage_path


def _build_local_image_data_url(image: Image) -> str:
    image_path = _resolve_local_image_path(image)
    if not image_path.exists() or not image_path.is_file():
        raise RuntimeError(f"Local image file not found: {image_path}")

    try:
        image_bytes = image_path.read_bytes()
    except OSError as exc:
        raise RuntimeError(f"Failed to read local image file: {image_path}") from exc

    encoded = base64.b64encode(image_bytes).decode("ascii")
    return f"data:{image.mime_type};base64,{encoded}"


def _resolve_local_image_path(image: Image) -> Path:
    storage_path = Path(image.storage_path)
    if storage_path.exists():
        return storage_path

    parsed = urlparse(image.storage_path)
    static_prefix = "/static/"
    if parsed.path.startswith(static_prefix):
        relative_parts = parsed.path.removeprefix(static_prefix).split("/")
        return Path(get_settings().local_storage_path).joinpath(*relative_parts)

    raise RuntimeError("Local image storage path cannot be resolved")


def get_analysis_provider() -> AnalysisProvider:
    settings = get_settings()
    provider = settings.analysis_provider.strip().lower()
    if provider == "dummy":
        return DummyAnalysisProvider()
    if provider == "openai":
        return OpenAIAnalysisProvider()
    raise AnalysisProviderError(f"Unsupported ANALYSIS_PROVIDER: {settings.analysis_provider}")
