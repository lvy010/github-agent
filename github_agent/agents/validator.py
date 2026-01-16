from __future__ import annotations

from dataclasses import dataclass

from github_agent.agents.action import ActionResult


@dataclass
class ValidationResult:
    ok: bool
    issues: list[str]


class ValidationAgent:
    def validate(self, result: ActionResult) -> ValidationResult:
        issues: list[str] = []
        if result.target.kind == "user":
            if not result.user:
                issues.append("未获取到用户基础信息")
            if not result.repos:
                issues.append("未获取到用户仓库列表")
        if result.target.kind == "repo":
            if not result.repo:
                issues.append("未获取到仓库基础信息")
            if not result.languages:
                issues.append("未获取到仓库语言分布")
        return ValidationResult(ok=not issues, issues=issues)

