
import pytest

from src.repository_doctor.ingestion.file_filter import should_include_file
from src.repository_doctor.ingestion.github_client import parse_github_url


def test_valid_github_url():

    owner, repo = parse_github_url(
        "https://github.com/pallets/flask"
    )

    assert owner == "pallets"
    assert repo == "flask"


def test_github_url_with_git_extension():

    owner, repo = parse_github_url(
        "https://github.com/pallets/flask.git"
    )

    assert repo == "flask"


def test_invalid_github_url():

    with pytest.raises(ValueError):

        parse_github_url(
            "https://example.com/project"
        )


def test_nested_github_url_rejected():

    with pytest.raises(ValueError):

        parse_github_url(
            "https://github.com/pallets/flask/tree/main"
        )


def test_python_file_included():

    assert should_include_file(
        "src/main.py"
    ) is True


def test_node_modules_excluded():

    assert should_include_file(
        "node_modules/package/index.js"
    ) is False


def test_image_excluded():

    assert should_include_file(
        "assets/logo.png"
    ) is False
