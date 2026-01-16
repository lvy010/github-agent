from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from openai import OpenAI

from github_agent.config import Settings


class LLMProvider(Protocol):
    is_available: bool

    def generate(self, prompt: str) -> str:
        ...


@dataclass
class OpenAIProvider:
    api_key: str
    model: str
    base_url: str | None = None
    is_available: bool = True

    def __post_init__(self) -> None:
        if self.base_url:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        else:
            self.client = OpenAI(api_key=self.api_key)

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个严谨的 GitHub 调研助手。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""


@dataclass
class MockProvider:
    is_available: bool = False

    def generate(self, prompt: str) -> str:
        return "未检测到可用 LLM Key，仅输出基于 GitHub 数据的结构化摘要。"


def build_provider(settings: Settings) -> LLMProvider:
    if settings.provider == "openai" and settings.openai_api_key:
        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.model,
            base_url=settings.openai_base_url,
        )
    return MockProvider()

