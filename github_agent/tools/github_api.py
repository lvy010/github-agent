from __future__ import annotations

from dataclasses import dataclass
import requests


BASE_URL = "https://api.github.com"


@dataclass
class GitHubClient:
    token: str | None = None

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get(self, path: str, params: dict | None = None) -> dict | list:
        response = requests.get(
            f"{BASE_URL}{path}",
            headers=self._headers(),
            params=params,
            timeout=20,
        )
        if response.status_code >= 400:
            return {}
        return response.json()

    def get_user(self, username: str) -> dict:
        return self._get(f"/users/{username}")

    def list_repos(self, username: str, limit: int = 30) -> list[dict]:
        data = self._get(
            f"/users/{username}/repos",
            params={"per_page": min(limit, 100), "sort": "updated"},
        )
        return data if isinstance(data, list) else []

    def get_repo(self, owner: str, repo: str) -> dict:
        return self._get(f"/repos/{owner}/{repo}")

    def get_repo_languages(self, owner: str, repo: str) -> dict:
        data = self._get(f"/repos/{owner}/{repo}/languages")
        return data if isinstance(data, dict) else {}

    def list_contributors(self, owner: str, repo: str, limit: int = 10) -> list[dict]:
        data = self._get(
            f"/repos/{owner}/{repo}/contributors",
            params={"per_page": min(limit, 100)},
        )
        return data if isinstance(data, list) else []

    def get_repo_readme(self, owner: str, repo: str) -> str:
        response = requests.get(
            f"{BASE_URL}/repos/{owner}/{repo}/readme",
            headers={**self._headers(), "Accept": "application/vnd.github.raw+json"},
            timeout=20,
        )
        if response.status_code >= 400:
            return ""
        return response.text

    def get_repo_topics(self, owner: str, repo: str) -> list[str]:
        data = self._get(f"/repos/{owner}/{repo}/topics")
        if isinstance(data, dict):
            return data.get("names", [])
        return []

    def list_issues(self, owner: str, repo: str, state: str = "open", limit: int = 10) -> list[dict]:
        data = self._get(
            f"/repos/{owner}/{repo}/issues",
            params={"state": state, "per_page": min(limit, 100)},
        )
        if not isinstance(data, list):
            return []
        return [item for item in data if "pull_request" not in item]

    def list_prs(self, owner: str, repo: str, state: str = "open", limit: int = 10) -> list[dict]:
        data = self._get(
            f"/repos/{owner}/{repo}/pulls",
            params={"state": state, "per_page": min(limit, 100)},
        )
        return data if isinstance(data, list) else []

    def search_repositories(self, query: str, limit: int = 10) -> list[dict]:
        data = self._get(
            "/search/repositories",
            params={"q": query, "per_page": min(limit, 100)},
        )
        if isinstance(data, dict):
            return data.get("items", [])
        return []

    def search_users(self, query: str, limit: int = 10) -> list[dict]:
        data = self._get(
            "/search/users",
            params={"q": query, "per_page": min(limit, 100)},
        )
        if isinstance(data, dict):
            return data.get("items", [])
        return []

    def search_issues(self, query: str, limit: int = 10) -> list[dict]:
        data = self._get(
            "/search/issues",
            params={"q": query, "per_page": min(limit, 100)},
        )
        if isinstance(data, dict):
            return data.get("items", [])
        return []

