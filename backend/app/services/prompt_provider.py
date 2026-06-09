from dataclasses import dataclass
from typing import Any, Protocol

from app.models import AnalysisResult, Image, OCRResult


PROMPT_TYPES = ("text_to_image_prompt", "video_prompt", "creative_brief")


@dataclass(frozen=True)
class PromptProviderInput:
    image: Image
    ocr_result: OCRResult | None
    analysis_result: AnalysisResult | None


@dataclass(frozen=True)
class PromptProviderResult:
    prompt_type: str
    content: str
    source_snapshot: dict[str, Any]


class PromptProvider(Protocol):
    def generate(self, data: PromptProviderInput) -> list[PromptProviderResult]:
        pass


class DummyPromptProvider:
    def generate(self, data: PromptProviderInput) -> list[PromptProviderResult]:
        image = data.image
        ocr_text = (
            data.ocr_result.text
            if data.ocr_result is not None and data.ocr_result.status == "succeeded"
            else ""
        )
        analysis = data.analysis_result if data.analysis_result and data.analysis_result.status == "succeeded" else None
        summary = analysis.summary if analysis else "缺少 AI 拆解结果"
        hook = analysis.hook if analysis else "突出强视觉冲击和即时奖励"
        selling_points = analysis.selling_points if analysis else ["角色展示", "奖励刺激", "快速行动"]
        pain_points = analysis.pain_points if analysis else ["注意力停留短", "转化动机需要更直接"]
        visual_elements = analysis.visual_elements if analysis else ["背景", "角色", "道具", "特效", "UI", "文案"]
        copywriting = analysis.copywriting if analysis and analysis.copywriting else ocr_text or "未提取文案"
        call_to_action = analysis.call_to_action if analysis and analysis.call_to_action else "立即下载/开始游戏"
        size_label = (
            f"{image.width}x{image.height}"
            if image.width is not None and image.height is not None
            else "未知尺寸"
        )
        source_snapshot = {
            "provider": "dummy",
            "image_filename": image.original_filename,
            "image_size": size_label,
            "ocr_text": ocr_text or None,
            "analysis_summary": summary,
        }

        text_to_image_prompt = "\n".join(
            [
                "生成一张游戏买量广告图，要求画面结构参考以下拆解：",
                f"- 核心钩子：{hook}",
                f"- 画面元素：{', '.join(visual_elements)}",
                f"- 卖点：{', '.join(selling_points)}",
                f"- 文案：{copywriting}",
                f"- 行动引导：{call_to_action}",
                "- 风格：高对比、强反馈、适合移动端信息流广告首屏",
                "- 注意：相似结构但不要直接复制原图。",
            ]
        )
        video_prompt = "\n".join(
            [
                "生成一条 6-10 秒游戏买量短视频创意：",
                f"1. 前 2 秒用「{hook}」制造停留。",
                f"2. 中段展示 {', '.join(visual_elements[:4])}，突出 {', '.join(selling_points)}。",
                f"3. 结尾叠加文案「{copywriting}」和 CTA「{call_to_action}」。",
                "镜头节奏快，反馈明确，适合短视频信息流投放。",
            ]
        )
        creative_brief = "\n".join(
            [
                "创意简报",
                f"- 素材概述：{summary}",
                f"- 用户动机：{', '.join(pain_points)}",
                f"- 核心卖点：{', '.join(selling_points)}",
                f"- 关键视觉：{', '.join(visual_elements)}",
                f"- 建议文案：{copywriting}",
                f"- CTA：{call_to_action}",
                "- 变体方向：替换角色、调整奖励数字、改变背景氛围，但保留首屏钩子和 CTA 位置。",
            ]
        )

        return [
            PromptProviderResult("text_to_image_prompt", text_to_image_prompt, source_snapshot),
            PromptProviderResult("video_prompt", video_prompt, source_snapshot),
            PromptProviderResult("creative_brief", creative_brief, source_snapshot),
        ]


def get_prompt_provider() -> PromptProvider:
    return DummyPromptProvider()
