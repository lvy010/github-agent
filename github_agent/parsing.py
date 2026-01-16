from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Target:
    kind: str  # "user" | "repo"
    owner: str
    repo: str | None = None

    @property
    def label(self) -> str:
        if self.kind == "repo" and self.repo:
            return f"{self.owner}/{self.repo}"
        return self.owner


@dataclass
class Intent:
    wants_issues: bool = False
    wants_prs: bool = False
    wants_topics: bool = False
    wants_search: bool = False


USER_PATTERNS = [
    r"@([A-Za-z0-9-]{1,39})",
    r"用户[:：\s]+([A-Za-z0-9-]{1,39})",
]

REPO_PATTERNS = [
    r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
    r"仓库[:：\s]+([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
    r"\b([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)\b",
]


def parse_target(text: str) -> Target | None:
    for pattern in REPO_PATTERNS:
        match = re.search(pattern, text)
        if match:
            owner, repo = match.group(1), match.group(2)
            return Target(kind="repo", owner=owner, repo=repo)

    for pattern in USER_PATTERNS:
        match = re.search(pattern, text)
        if match:
            return Target(kind="user", owner=match.group(1))
    return None


def detect_intents(text: str) -> Intent:
    lowered = text.lower()
    return Intent(
        wants_issues=any(token in lowered for token in ["issue", "问题", "缺陷", "bug", "工单"]),
        wants_prs=any(token in lowered for token in ["pr", "pull request", "合并请求", "合并", "拉取请求"]),
        wants_topics=any(token in lowered for token in ["topic", "话题", "标签", "topics"]),
        wants_search=any(token in lowered for token in ["search", "搜索", "查找", "检索"]),
    )

