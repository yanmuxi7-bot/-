from dataclasses import dataclass
from typing import Protocol

from app.models import AnalysisResult, Image, OCRResult, PromptResult


@dataclass(frozen=True)
class TagSuggestion:
    name: str
    category: str | None = None
    color: str | None = None


@dataclass(frozen=True)
class TagProviderInput:
    image: Image
    ocr_result: OCRResult | None
    analysis_result: AnalysisResult | None
    prompt_results: list[PromptResult]


class TagProvider(Protocol):
    def suggest(self, data: TagProviderInput) -> list[TagSuggestion]:
        pass


class DummyTagProvider:
    def suggest(self, data: TagProviderInput) -> list[TagSuggestion]:
        text_chunks = [data.image.original_filename]
        if data.ocr_result is not None and data.ocr_result.status == "succeeded":
            text_chunks.append(data.ocr_result.text)
        if data.analysis_result is not None and data.analysis_result.status == "succeeded":
            text_chunks.extend(
                [
                    data.analysis_result.summary,
                    data.analysis_result.hook or "",
                    " ".join(data.analysis_result.selling_points or []),
                    " ".join(data.analysis_result.pain_points or []),
                    " ".join(data.analysis_result.visual_elements or []),
                    data.analysis_result.copywriting or "",
                    data.analysis_result.call_to_action or "",
                ]
            )
        text_chunks.extend(prompt.content for prompt in data.prompt_results)
        corpus = " ".join(text_chunks).lower()

        suggestions = [
            TagSuggestion("角色展示", "visual", "#2563eb"),
            TagSuggestion("奖励驱动", "creative", "#16a34a"),
            TagSuggestion("CTA强", "copywriting", "#dc2626"),
        ]

        if any(keyword in corpus for keyword in ["福利", "礼包", "reward", "bonus", "奖励"]):
            suggestions.append(TagSuggestion("福利刺激", "creative", "#ea580c"))
            suggestions.append(TagSuggestion("限时礼包", "offer", "#d97706"))
        if any(keyword in corpus for keyword in ["ui", "按钮", "下载", "立即", "开始"]):
            suggestions.append(TagSuggestion("UI截图", "visual", "#7c3aed"))
        if any(keyword in corpus for keyword in ["二次元", "anime", "少女", "角色"]):
            suggestions.append(TagSuggestion("二次元", "genre", "#db2777"))
        if any(keyword in corpus for keyword in ["slg", "策略", "城堡", "战争"]):
            suggestions.append(TagSuggestion("SLG", "genre", "#475569"))
        if any(keyword in corpus for keyword in ["rpg", "冒险", "英雄", "装备"]):
            suggestions.append(TagSuggestion("RPG", "genre", "#0891b2"))
        if any(keyword in corpus for keyword in ["真人", "口播", "live action"]):
            suggestions.append(TagSuggestion("真人口播", "format", "#0f766e"))

        return _dedupe_suggestions(suggestions)


def _dedupe_suggestions(suggestions: list[TagSuggestion]) -> list[TagSuggestion]:
    seen: set[str] = set()
    deduped: list[TagSuggestion] = []
    for suggestion in suggestions:
        normalized_name = suggestion.name.strip()
        if not normalized_name or normalized_name in seen:
            continue
        seen.add(normalized_name)
        deduped.append(
            TagSuggestion(
                name=normalized_name,
                category=suggestion.category,
                color=suggestion.color,
            )
        )
    return deduped


def get_tag_provider() -> TagProvider:
    return DummyTagProvider()
