from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from github_agent.agents import AnswerAgent, ActionAgent, PlanningAgent, ValidationAgent
from github_agent.config import load_settings
from github_agent.llm.provider import build_provider
from github_agent.orchestrator import Orchestrator
from github_agent.parsing import Target, parse_target
from github_agent.server import run_server
from github_agent.tools.github_api import GitHubClient


app = typer.Typer(add_completion=False)
console = Console()


def _banner(model: str) -> None:
    banner = (
        "██████╗ ██╗████████╗██╗  ██╗██╗   ██╗██████╗\n"
        "██╔══██╗██║╚══██╔══╝██║  ██║██║   ██║██╔══██╗\n"
        "██║  ██║██║   ██║   ███████║██║   ██║██████╔╝\n"
        "██║  ██║██║   ██║   ██╔══██║██║   ██║██╔══██╗\n"
        "██████╔╝██║   ██║   ██║  ██║╚██████╔╝██║  ██║\n"
        "╚═════╝ ╚═╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝\n"
    )
    console.print(Panel.fit(banner, title="GitHub Agent", border_style="cyan"))
    console.print("[bold]GitHub 自主调研代理[/bold]")
    console.print("[dim]对 GitHub 用户与仓库进行深度交互与分析。[/dim]")
    console.print(f"[dim]当前模型: {model}[/dim]")
    console.print("[dim]输入 /model 查看切换提示，/help 查看命令。[/dim]\n")


def _print_plan(steps: list[str]) -> None:
    table = Table(title="研究计划", show_header=False, box=None)
    for idx, step in enumerate(steps, start=1):
        table.add_row(f"{idx}.", step)
    console.print(table)


def _print_answer(answer: str) -> None:
    console.print(Panel(answer, title="分析结论", border_style="green"))


def _build_orchestrator() -> Orchestrator:
    settings = load_settings()
    provider = build_provider(settings)
    client = GitHubClient(token=settings.github_token)
    return Orchestrator(
        planner=PlanningAgent(),
        action=ActionAgent(client),
        validator=ValidationAgent(),
        answer=AnswerAgent(provider),
    )


def _handle_query(
    orchestrator: Orchestrator,
    query: str,
    target: Target,
    history: list[tuple[str, str]],
) -> str:
    result = orchestrator.run(query, target, history=history)
    _print_plan(result.plan.steps)
    if not result.validation.ok:
        console.print("[yellow]数据不完整：[/yellow]")
        for issue in result.validation.issues:
            console.print(f"- {issue}")
    _print_answer(result.answer.summary)
    return result.answer.summary


def _print_search_results(items: list[dict], title: str, fields: list[tuple[str, str]]) -> None:
    table = Table(title=title, show_lines=False)
    for header, _ in fields:
        table.add_column(header)
    for item in items:
        row = [str(item.get(key, "")) for _, key in fields]
        table.add_row(*row)
    console.print(table)


@dataclass
class SessionState:
    current_target: Optional[Target] = None
    history: list[tuple[str, str]] = field(default_factory=list)

    def add_history(self, question: str, answer: str) -> None:
        self.history.append((question, answer))
        self.history = self.history[-5:]


@app.command()
def start() -> None:
    """启动交互式 GitHub 调研代理。"""
    settings = load_settings()
    _banner(settings.model)
    orchestrator = _build_orchestrator()
    client = GitHubClient(token=settings.github_token)
    session = SessionState()

    console.print("[dim]输入 /help 查看命令，/exit 退出。[/dim]")
    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n再见！")
            return

        if not text:
            continue

        if text.startswith("/exit") or text.startswith("/quit"):
            console.print("再见！")
            return

        if text.startswith("/help"):
            console.print(
                "/user <username>  设置当前用户目标\n"
                "/repo <owner>/<repo>  设置当前仓库目标\n"
                "/search <query>  搜索仓库\n"
                "/topic <topic>  按话题搜索仓库\n"
                "/issues <owner>/<repo> [state]  查看仓库 Issues\n"
                "/prs <owner>/<repo> [state]  查看仓库 PRs\n"
                "/context  查看最近对话\n"
                "/clear  清空会话上下文\n"
                "/model <model>  仅展示切换提示\n"
                "/exit  退出"
            )
            continue

        if text.startswith("/model"):
            console.print("已记录模型切换需求，请更新 .env 后重启。")
            continue

        if text.startswith("/user"):
            parts = text.split(maxsplit=1)
            if len(parts) == 2:
                session.current_target = Target(kind="user", owner=parts[1].strip().lstrip("@"))
                console.print(f"已设置目标用户: {session.current_target.label}")
            else:
                console.print("用法: /user <username>")
            continue

        if text.startswith("/repo"):
            parts = text.split(maxsplit=1)
            if len(parts) == 2 and "/" in parts[1]:
                owner, repo = parts[1].split("/", maxsplit=1)
                session.current_target = Target(kind="repo", owner=owner.strip(), repo=repo.strip())
                console.print(f"已设置目标仓库: {session.current_target.label}")
            else:
                console.print("用法: /repo <owner>/<repo>")
            continue

        if text.startswith("/context"):
            if not session.history:
                console.print("暂无历史对话。")
            else:
                for idx, (question, answer) in enumerate(session.history, start=1):
                    console.print(f"{idx}. Q: {question}\n   A: {answer[:160]}...")
            continue

        if text.startswith("/clear"):
            session.history.clear()
            console.print("已清空会话上下文。")
            continue

        if text.startswith("/search"):
            parts = text.split(maxsplit=1)
            if len(parts) == 2:
                items = client.search_repositories(parts[1], limit=8)
                _print_search_results(
                    items,
                    "仓库搜索结果",
                    [("Repo", "full_name"), ("Stars", "stargazers_count"), ("Lang", "language")],
                )
            else:
                console.print("用法: /search <query>")
            continue

        if text.startswith("/topic"):
            parts = text.split(maxsplit=1)
            if len(parts) == 2:
                query = f"topic:{parts[1]}"
                items = client.search_repositories(query, limit=8)
                _print_search_results(
                    items,
                    f"话题搜索: {parts[1]}",
                    [("Repo", "full_name"), ("Stars", "stargazers_count"), ("Lang", "language")],
                )
            else:
                console.print("用法: /topic <topic>")
            continue

        if text.startswith("/issues"):
            parts = text.split(maxsplit=2)
            if len(parts) >= 2 and "/" in parts[1]:
                owner, repo = parts[1].split("/", maxsplit=1)
                state = parts[2] if len(parts) == 3 else "open"
                items = client.list_issues(owner, repo, state=state, limit=8)
                _print_search_results(
                    items,
                    f"Issues: {owner}/{repo} ({state})",
                    [("Title", "title"), ("State", "state")],
                )
            else:
                console.print("用法: /issues <owner>/<repo> [state]")
            continue

        if text.startswith("/prs"):
            parts = text.split(maxsplit=2)
            if len(parts) >= 2 and "/" in parts[1]:
                owner, repo = parts[1].split("/", maxsplit=1)
                state = parts[2] if len(parts) == 3 else "open"
                items = client.list_prs(owner, repo, state=state, limit=8)
                _print_search_results(
                    items,
                    f"PRs: {owner}/{repo} ({state})",
                    [("Title", "title"), ("State", "state")],
                )
            else:
                console.print("用法: /prs <owner>/<repo> [state]")
            continue

        target = parse_target(text) or session.current_target
        if not target:
            console.print("请在问题中指定 GitHub 用户或仓库，例如 @torvalds 或 torvalds/linux")
            continue

        answer = _handle_query(orchestrator, text, target, session.history)
        session.add_history(text, answer)


@app.command()
def query(text: str) -> None:
    """执行一次性调研查询。"""
    orchestrator = _build_orchestrator()
    target = parse_target(text)
    if not target:
        console.print("请在问题中指定 GitHub 用户或仓库，例如 @torvalds 或 torvalds/linux")
        raise typer.Exit(code=2)
    _handle_query(orchestrator, text, target, history=[])


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8910) -> None:
    """启动本地 HTTP API，供 Ink UI 调用。"""
    run_server(host=host, port=port)


def main() -> None:
    app()


if __name__ == "__main__":
    sys.exit(main())

