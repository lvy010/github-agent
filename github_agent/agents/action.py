from __future__ import annotations

from dataclasses import dataclass

from github_agent.parsing import Intent, Target, detect_intents
from github_agent.tools.github_api import GitHubClient


@dataclass
class ActionResult:
    target: Target
    user: dict | None = None
    repo: dict | None = None
    repos: list[dict] | None = None
    languages: dict | None = None
    contributors: list[dict] | None = None
    readme: str | None = None
    topics: list[str] | None = None
    issues: list[dict] | None = None
    prs: list[dict] | None = None


class ActionAgent:
    def __init__(self, client: GitHubClient) -> None:
        self.client = client

    def execute(self, target: Target, query: str) -> ActionResult:
        intents = detect_intents(query)
        if target.kind == "user":
            user = self.client.get_user(target.owner)
            repos = self.client.list_repos(target.owner, limit=30)
            return ActionResult(target=target, user=user, repos=repos)

        repo = self.client.get_repo(target.owner, target.repo or "")
        languages = self.client.get_repo_languages(target.owner, target.repo or "")
        contributors = self.client.list_contributors(target.owner, target.repo or "", limit=10)
        readme = self.client.get_repo_readme(target.owner, target.repo or "")
        topics = self.client.get_repo_topics(target.owner, target.repo or "")
        issues = self.client.list_issues(target.owner, target.repo or "", limit=10) if intents.wants_issues else None
        prs = self.client.list_prs(target.owner, target.repo or "", limit=10) if intents.wants_prs else None
        return ActionResult(
            target=target,
            repo=repo,
            languages=languages,
            contributors=contributors,
            readme=readme,
            topics=topics,
            issues=issues,
            prs=prs,
        )

