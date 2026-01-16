from __future__ import annotations

from dataclasses import dataclass
from textwrap import shorten

from github_agent.agents.action import ActionResult
from github_agent.llm.provider import LLMProvider


@dataclass
class Answer:
    summary: str


class AnswerAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def respond(
        self,
        query: str,
        result: ActionResult,
        history: list[tuple[str, str]] | None = None,
    ) -> Answer:
        if self.provider.is_available:
            return Answer(summary=self._respond_with_llm(query, result, history))
        return Answer(summary=self._respond_with_template(query, result, history))

    def _respond_with_llm(
        self,
        query: str,
        result: ActionResult,
        history: list[tuple[str, str]] | None,
    ) -> str:
        prompt = self._build_prompt(query, result, history)
        try:
            return self.provider.generate(prompt)
        except Exception as exc:
            fallback = self._respond_with_template(query, result, history)
            return (
                "LLM 调用失败，已回退为结构化摘要。\n"
                f"错误信息: {exc}\n\n"
                f"{fallback}"
            )

    def _respond_with_template(
        self,
        query: str,
        result: ActionResult,
        history: list[tuple[str, str]] | None,
    ) -> str:
        if result.target.kind == "user":
            repos = result.repos or []
            top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:5]
            repo_lines = [
                f"- {repo.get('full_name')} ⭐ {repo.get('stargazers_count', 0)}"
                for repo in top_repos
            ]
            history_note = _format_history(history)
            return (
                f"目标用户: {result.target.label}\n"
                f"问题: {query}\n"
                f"公开仓库数量: {result.user.get('public_repos', '未知') if result.user else '未知'}\n"
                f"简介: {result.user.get('bio', '无') if result.user else '无'}\n"
                f"{history_note}"
                "代表仓库:\n"
                + ("\n".join(repo_lines) if repo_lines else "- 暂无可用仓库数据")
            )

        readme_preview = shorten(result.readme or "", width=240, placeholder=" ...")
        languages = result.languages or {}
        lang_summary = ", ".join(sorted(languages.keys())[:6]) or "未知"
        topics = ", ".join(result.topics or []) or "无"
        issues_preview = _format_items(result.issues, "title")
        prs_preview = _format_items(result.prs, "title")
        history_note = _format_history(history)
        return (
            f"目标仓库: {result.target.label}\n"
            f"问题: {query}\n"
            f"Stars: {result.repo.get('stargazers_count', '未知') if result.repo else '未知'}\n"
            f"Forks: {result.repo.get('forks_count', '未知') if result.repo else '未知'}\n"
            f"主要语言: {lang_summary}\n"
            f"话题标签: {topics}\n"
            f"{history_note}"
            f"Issues 摘要: {issues_preview}\n"
            f"PR 摘要: {prs_preview}\n"
            f"README 摘要: {readme_preview or '无'}"
        )

    def _build_prompt(
        self,
        query: str,
        result: ActionResult,
        history: list[tuple[str, str]] | None,
    ) -> str:
        return (
            "你是一个 GitHub 调研代理，请基于以下数据回答用户问题。\n"
            f"用户问题: {query}\n"
            f"历史对话: {history or []}\n"
            f"目标类型: {result.target.kind}\n"
            f"目标: {result.target.label}\n"
            f"用户数据: {result.user}\n"
            f"仓库数据: {result.repo}\n"
            f"语言分布: {result.languages}\n"
            f"贡献者: {result.contributors}\n"
            f"话题标签: {result.topics}\n"
            f"Issues: {result.issues}\n"
            f"PRs: {result.prs}\n"
            f"README 片段: {result.readme[:2000] if result.readme else ''}\n"
            "请输出结构化结论与建议。"
        )


def _format_items(items: list[dict] | None, key: str) -> str:
    if not items:
        return "无"
    titles = [item.get(key, "") for item in items[:5]]
    titles = [title for title in titles if title]
    return " / ".join(titles) if titles else "无"


def _format_history(history: list[tuple[str, str]] | None) -> str:
    if not history:
        return ""
    last_questions = [item[0] for item in history[-2:]]
    return f"历史问题参考: {' | '.join(last_questions)}\n"

