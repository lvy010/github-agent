from __future__ import annotations

from dataclasses import dataclass

from github_agent.parsing import Target


@dataclass
class Plan:
    steps: list[str]


class PlanningAgent:
    def build_plan(self, query: str, target: Target | None) -> Plan:
        steps: list[str] = [
            "理解问题与调研目标",
            "确定需要的 GitHub 数据类型",
            "抓取目标数据并整理结构化摘要",
            "验证数据完整性并补充缺口",
            "输出结论与建议",
        ]
        if target and target.kind == "user":
            steps.insert(2, "拉取用户资料与仓库列表")
        if target and target.kind == "repo":
            steps.insert(2, "拉取仓库信息、README 与语言分布")
        return Plan(steps=steps)

