from dataclasses import dataclass
from typing import Protocol

from app.models import Image


@dataclass(frozen=True)
class OCRProviderResult:
    text: str
    language: str | None = None


class OCRProvider(Protocol):
    def extract_text(self, image: Image) -> OCRProviderResult:
        pass


class DummyOCRProvider:
    def extract_text(self, image: Image) -> OCRProviderResult:
        filename = image.original_filename.strip() or "未命名图片"
        text = f"模拟 OCR 文案：来自图片 {filename}。"
        return OCRProviderResult(text=text, language="zh")


def get_ocr_provider() -> OCRProvider:
    return DummyOCRProvider()
