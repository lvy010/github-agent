from __future__ import annotations

from dataclasses import dataclass

from github_agent.agents.action import ActionAgent, ActionResult
from github_agent.agents.answer import AnswerAgent, Answer
from github_agent.agents.planner import PlanningAgent, Plan
from github_agent.agents.validator import ValidationAgent, ValidationResult
from github_agent.parsing import Target


@dataclass
class OrchestratorResult:
    plan: Plan
    action: ActionResult
    validation: ValidationResult
    answer: Answer


class Orchestrator:
    def __init__(
        self,
        planner: PlanningAgent,
        action: ActionAgent,
        validator: ValidationAgent,
        answer: AnswerAgent,
    ) -> None:
        self.planner = planner
        self.action = action
        self.validator = validator
        self.answer = answer

    def run(self, query: str, target: Target, history: list[tuple[str, str]] | None = None) -> OrchestratorResult:
        plan = self.planner.build_plan(query, target)
        action_result = self.action.execute(target, query)
        validation = self.validator.validate(action_result)
        answer = self.answer.respond(query, action_result, history=history)
        return OrchestratorResult(
            plan=plan,
            action=action_result,
            validation=validation,
            answer=answer,
        )

