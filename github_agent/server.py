from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from github_agent.agents import AnswerAgent, ActionAgent, PlanningAgent, ValidationAgent
from github_agent.config import load_settings
from github_agent.llm.provider import build_provider
from github_agent.orchestrator import Orchestrator
from github_agent.parsing import Target, parse_target
from github_agent.tools.github_api import GitHubClient


class _Handler(BaseHTTPRequestHandler):
    orchestrator = None

    def _json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._json(200, {"ok": True})
            return
        self._json(404, {"error": "not_found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/query":
            self._json(404, {"error": "not_found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid_json"})
            return

        query = payload.get("query", "").strip()
        target_raw = payload.get("target", "").strip()
        history_raw = payload.get("history", [])
        if not query:
            self._json(400, {"error": "missing_query"})
            return

        target: Target | None = parse_target(query)
        if not target and target_raw:
            if "/" in target_raw:
                owner, repo = target_raw.split("/", maxsplit=1)
                target = Target(kind="repo", owner=owner, repo=repo)
            else:
                target = Target(kind="user", owner=target_raw.lstrip("@"))

        if not target:
            self._json(400, {"error": "missing_target"})
            return

        history = []
        if isinstance(history_raw, list):
            for item in history_raw:
                if isinstance(item, (list, tuple)) and len(item) == 2:
                    history.append((str(item[0]), str(item[1])))
        result = self.orchestrator.run(query, target, history=history)
        self._json(
            200,
            {
                "target": {"kind": target.kind, "label": target.label},
                "plan": result.plan.steps,
                "validation": {"ok": result.validation.ok, "issues": result.validation.issues},
                "answer": result.answer.summary,
            },
        )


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


def run_server(host: str = "127.0.0.1", port: int = 8910) -> None:
    _Handler.orchestrator = _build_orchestrator()
    server = HTTPServer((host, port), _Handler)
    print(f"GitHub Agent API listening on http://{host}:{port}")
    server.serve_forever()

