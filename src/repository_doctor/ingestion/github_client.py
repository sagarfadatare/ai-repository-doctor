
import re
from urllib.parse import unquote, urlparse

import httpx

from configs.settings import settings

GITHUB_API = "https://api.github.com"


def parse_github_url(url: str) -> tuple[str, str]:

    parsed = urlparse(url.strip())

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS GitHub URLs are supported.")

    if parsed.hostname != "github.com":
        raise ValueError("URL must belong to github.com.")

    if parsed.username or parsed.password or parsed.port:
        raise ValueError("Invalid GitHub URL.")

    if parsed.query or parsed.fragment:
        raise ValueError("Query parameters are not supported.")

    parts = [
        unquote(part)
        for part in parsed.path.strip("/").split("/")
    ]

    if len(parts) != 2:
        raise ValueError(
            "Enter a repository URL, not a GitHub subpage."
        )

    owner, repo = parts

    if repo.endswith(".git"):
        repo = repo[:-4]

    pattern = r"^[A-Za-z0-9_.-]+$"

    if not re.fullmatch(pattern, owner):
        raise ValueError("Invalid GitHub owner name.")

    if not re.fullmatch(pattern, repo):
        raise ValueError("Invalid repository name.")

    if owner in {".", ".."} or repo in {".", ".."}:
        raise ValueError("Invalid repository path.")

    return owner, repo


class GitHubClient:

    def __init__(self):

        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        if settings.GITHUB_TOKEN:
            self.headers["Authorization"] = (
                f"Bearer {settings.GITHUB_TOKEN}"
            )

        self.client = httpx.Client(
            headers=self.headers,
            timeout=30.0,
            follow_redirects=True
        )

    def get_repository(
        self,
        owner: str,
        repo: str
    ) -> dict:

        url = f"{GITHUB_API}/repos/{owner}/{repo}"

        response = self.client.get(url)

        if response.status_code == 404:
            raise ValueError(
                "Repository not found or access denied."
            )

        if response.status_code == 403:
            raise RuntimeError(
                "GitHub API rate limit or access restriction."
            )

        response.raise_for_status()

        return response.json()

    def download_archive(
        self,
        owner: str,
        repo: str,
        branch: str,
        max_bytes: int
    ) -> bytes:

        url = (
            f"{GITHUB_API}/repos/{owner}/{repo}"
            f"/zipball/{branch}"
        )

        chunks = []
        total_size = 0

        with self.client.stream(
            "GET",
            url,
            timeout=120.0
        ) as response:

            response.raise_for_status()

            content_length = response.headers.get(
                "content-length"
            )

            if content_length:
                if int(content_length) > max_bytes:
                    raise ValueError(
                        "Repository archive exceeds size limit."
                    )

            for chunk in response.iter_bytes():

                total_size += len(chunk)

                if total_size > max_bytes:
                    raise ValueError(
                        "Repository archive exceeds size limit."
                    )

                chunks.append(chunk)

        return b"".join(chunks)

    def close(self):
        self.client.close()
