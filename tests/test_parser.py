
from src.repository_doctor.parsers.python_parser import extract_python_structure


def test_extract_functions():

    code = """
def hello(name):
    return f"Hello {name}"
"""

    result = extract_python_structure(code)

    assert len(result["functions"]) == 1
    assert result["functions"][0]["name"] == "hello"


def test_extract_classes():

    code = """
class UserService:
    pass
"""

    result = extract_python_structure(code)

    assert len(result["classes"]) == 1
    assert result["classes"][0]["name"] == "UserService"


def test_extract_imports():

    code = """
import os
from pathlib import Path
"""

    result = extract_python_structure(code)

    assert len(result["imports"]) == 2


def test_detect_syntax_error():

    code = """
def hello(
"""

    result = extract_python_structure(code)

    assert len(result["syntax_errors"]) > 0
