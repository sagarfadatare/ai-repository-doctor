
import shutil
import stat
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

from configs.settings import settings

from .file_filter import should_include_file
from .github_client import GitHubClient
from .repository_metadata import build_repository_summary

DATA_DIR = Path("data/repositories")


def ingest_repository(repo_url: str) -> dict:

    from .github_client import parse_github_url

    owner, repo = parse_github_url(repo_url)

    github = GitHubClient()

    try:
        metadata = github.get_repository(owner, repo)

        if metadata.get("size", 0) > 100_000:
            raise ValueError(
                "Repository is too large for this initial version."
            )

        branch = metadata["default_branch"]

        max_archive_bytes = 100 * 1024 * 1024

        archive = github.download_archive(
            owner,
            repo,
            branch,
            max_archive_bytes
        )

    finally:
        github.close()

    try:
        zip_file = ZipFile(BytesIO(archive))
    except BadZipFile:
        raise ValueError("Invalid repository ZIP archive.")

    repository_id = (
        f"{owner}_{repo}_{metadata['default_branch']}"
    )

    target_dir = DATA_DIR / repository_id

    target_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    files = []
    total_size = 0

    max_files = settings.MAX_REPOSITORY_FILES
    max_file_size = settings.MAX_FILE_SIZE_KB * 1024
    max_total_size = 100 * 1024 * 1024

    try:

        with zip_file:

            members = zip_file.infolist()

            if len(members) > max_files * 10 + 100:
                raise ValueError(
                    "Repository contains too many archive entries."
                )

            root_prefix = None

            for member in members:

                member_path = PurePosixPath(member.filename)

                if member_path.is_absolute():
                    continue

                if any(
                    part in {"..", ""}
                    for part in member_path.parts
                ):
                    continue

                if root_prefix is None:
                    root_prefix = member_path.parts[0]

                relative_parts = member_path.parts[1:]

                if not relative_parts:
                    continue

                relative_path = PurePosixPath(
                    *relative_parts
                )

                if not should_include_file(
                    str(relative_path)
                ):
                    continue

                if member.is_dir():
                    continue

                mode = member.external_attr >> 16

                if stat.S_ISLNK(mode):
                    continue

                if member.file_size > max_file_size:
                    continue

                if len(files) >= max_files:
                    break

                total_size += member.file_size

                if total_size > max_total_size:
                    break

                destination = (
                    target_dir.joinpath(
                        *relative_path.parts
                    )
                )

                resolved_target = destination.resolve()
                resolved_root = target_dir.resolve()

                if not resolved_target.is_relative_to(
                    resolved_root
                ):
                    continue

                destination.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                content = zip_file.read(member)

                if len(content) != member.file_size:
                    raise ValueError(
                        "Archive member size mismatch."
                    )

                destination.write_bytes(content)

                files.append({
                    "path": str(relative_path),
                    "size": len(content)
                })

    except Exception:
        shutil.rmtree(target_dir, ignore_errors=True)
        raise

    if not files:
        shutil.rmtree(target_dir, ignore_errors=True)
        raise ValueError(
            "No supported source files found."
        )

    summary = build_repository_summary(
        metadata,
        files
    )

    return {
        "status": "success",
        "repository_id": repository_id,
        "repository_path": str(target_dir.resolve()),
        "summary": summary,
        "files": files
    }
