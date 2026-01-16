from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Settings:
    provider: str
    model: str
    openai_api_key: str | None
    openai_base_url: str | None
    anthropic_api_key: str | None
    google_api_key: str | None
    ollama_base_url: str | None
    github_token: str | None
    tavily_api_key: str | None


def _detect_provider(env: dict[str, str]) -> str:
    if env.get("GITHUB_AGENT_PROVIDER"):
        return env["GITHUB_AGENT_PROVIDER"].strip().lower()
    if env.get("OPENAI_API_KEY"):
        return "openai"
    if env.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if env.get("GOOGLE_API_KEY"):
        return "google"
    if env.get("OLLAMA_BASE_URL"):
        return "ollama"
    return "mock"


def _detect_model(env: dict[str, str], provider: str) -> str:
    if env.get("GITHUB_AGENT_MODEL"):
        return env["GITHUB_AGENT_MODEL"].strip()
    if provider == "openai":
        return "gpt-4.1-mini"
    if provider == "anthropic":
        return "claude-3-5-sonnet-latest"
    if provider == "google":
        return "gemini-1.5-pro"
    if provider == "ollama":
        return "llama3.1"
    return "local-summary"


def load_settings() -> Settings:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)
    env = dict(os.environ)
    provider = _detect_provider(env)
    model = _detect_model(env, provider)
    return Settings(
        provider=provider,
        model=model,
        openai_api_key=env.get("OPENAI_API_KEY"),
        openai_base_url=env.get("OPENAI_BASE_URL"),
        anthropic_api_key=env.get("ANTHROPIC_API_KEY"),
        google_api_key=env.get("GOOGLE_API_KEY"),
        ollama_base_url=env.get("OLLAMA_BASE_URL"),
        github_token=env.get("GITHUB_TOKEN"),
        tavily_api_key=env.get("TAVILY_API_KEY"),
    )

