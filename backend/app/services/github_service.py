from __future__ import annotations

import re
import shutil
import uuid
import logging
from pathlib import Path
from typing import Optional, Tuple

import httpx
from git import Repo, GitCommandError

from app.config import get_settings
from app.models.schemas import RepoMeta

logger = logging.getLogger("repo_insight.github")

GITHUB_URL_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/(?P<owner>[\w.-]+)/(?P<repo>[\w.-]+?)(?:\.git)?/?$"
)


class InvalidRepoUrlError(ValueError):
    pass


class GitHubRateLimitError(RuntimeError):
    pass


def parse_github_url(url: str) -> Tuple[str, str]:
    match = GITHUB_URL_RE.match(url.strip())
    if not match:
        raise InvalidRepoUrlError(
            f"'{url}' does not look like a public GitHub repository URL. "
            "Expected something like https://github.com/owner/repo"
        )
    return match.group("owner"), match.group("repo")


async def fetch_repo_metadata(owner: str, repo: str) -> RepoMeta:
    settings = get_settings()
    headers = {"Accept": "application/vnd.github+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(f"https://api.github.com/repos/{owner}/{repo}", headers=headers)
        if resp.status_code == 404:
            raise InvalidRepoUrlError(f"Repository {owner}/{repo} was not found or is private.")
        if resp.status_code == 403 and resp.headers.get("X-RateLimit-Remaining") == "0":
            raise GitHubRateLimitError(
                "GitHub's public API rate limit was hit (60 requests/hour without a token). "
                "Add a GITHUB_TOKEN to backend/.env to raise this to 5,000/hour, then restart "
                "the backend — see https://github.com/settings/tokens. Otherwise, wait an hour "
                "and try again."
            )
        resp.raise_for_status()
        data = resp.json()

        langs_resp = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}/languages", headers=headers
        )
        languages = langs_resp.json() if langs_resp.status_code == 200 else {}

    return RepoMeta(
        owner=owner,
        name=repo,
        full_name=data.get("full_name", f"{owner}/{repo}"),
        url=data.get("html_url", f"https://github.com/{owner}/{repo}"),
        default_branch=data.get("default_branch", "main"),
        description=data.get("description"),
        stars=data.get("stargazers_count"),
        forks=data.get("forks_count"),
        primary_language=data.get("language"),
        languages=languages,
        topics=data.get("topics", []),
    )


def clone_repo(owner: str, repo: str, branch: Optional[str] = None) -> Path:
    """Shallow-clones the repo into a unique working directory and returns its path."""
    settings = get_settings()
    root = Path(settings.WORKDIR_ROOT)
    root.mkdir(parents=True, exist_ok=True)

    dest = root / f"{owner}__{repo}__{uuid.uuid4().hex[:8]}"
    clone_url = f"https://github.com/{owner}/{repo}.git"

    try:
        clone_kwargs = {"depth": settings.CLONE_DEPTH}
        if branch:
            clone_kwargs["branch"] = branch
        Repo.clone_from(clone_url, dest, **clone_kwargs)
    except GitCommandError as exc:
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        raise InvalidRepoUrlError(
            f"Failed to clone {clone_url}. Confirm the repository is public and the branch exists."
        ) from exc

    return dest


def cleanup_repo(path: Path) -> None:
    shutil.rmtree(path, ignore_errors=True)
