
from pathlib import Path

import tree_sitter_c
import tree_sitter_cpp
import tree_sitter_css
import tree_sitter_go
import tree_sitter_html
import tree_sitter_java
import tree_sitter_javascript
import tree_sitter_python
import tree_sitter_rust
import tree_sitter_typescript
from tree_sitter import Language, Parser

from .language_detector import detect_language
from .python_parser import extract_python_structure


def get_language(language_name: str):
    """Return the Tree-sitter grammar for a language."""

    language_map = {
        "python": tree_sitter_python.language(),
        "javascript": tree_sitter_javascript.language(),
        "typescript": tree_sitter_typescript.language_typescript(),
        "tsx": tree_sitter_typescript.language_tsx(),
        "html": tree_sitter_html.language(),
        "css": tree_sitter_css.language(),
        "java": tree_sitter_java.language(),
        "c": tree_sitter_c.language(),
        "cpp": tree_sitter_cpp.language(),
        "go": tree_sitter_go.language(),
        "rust": tree_sitter_rust.language(),
    }

    grammar = language_map.get(language_name)

    if grammar is None:
        return None

    return Language(grammar)


def node_text(node, source_bytes: bytes) -> str:
    return source_bytes[
        node.start_byte:node.end_byte
    ].decode("utf-8", errors="replace")


def extract_generic_structure(source_code: str, language_name: str):
    source_bytes = source_code.encode("utf-8")

    grammar = get_language(language_name)

    if grammar is None:
        raise ValueError(
            f"Unsupported Tree-sitter language: {language_name}"
        )

    parser = Parser(grammar)
    tree = parser.parse(source_bytes)

    result = {
        "functions": [],
        "classes": [],
        "imports": [],
        "exports": [],
        "syntax_errors": [],
        "metrics": {},
    }

    function_types = {
        "function_definition",
        "function_declaration",
        "function_expression",
        "function_item",
        "method_definition",
        "method_declaration",
        "arrow_function",
        "generator_function",
        "generator_function_declaration",
    }

    class_types = {
        "class_definition",
        "class_declaration",
        "class_body",
        "impl_item",
        "interface_declaration",
        "struct_item",
        "struct_specifier",
    }

    import_types = {
        "import_statement",
        "import_declaration",
        "import_from_statement",
        "use_declaration",
        "include_directive",
        "scoped_use_list",
    }

    export_types = {
        "export_statement",
        "export_declaration",
    }

    def get_name(node):
        for field in ("name", "declarator"):
            child = node.child_by_field_name(field)
            if child is not None:
                return node_text(child, source_bytes)

        return None

    def walk(node):
        node_type = node.type

        if node_type in function_types:
            result["functions"].append({
                "name": get_name(node),
                "node_type": node_type,
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
            })

        if node_type in class_types:
            result["classes"].append({
                "name": get_name(node),
                "node_type": node_type,
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
            })

        if node_type in import_types:
            result["imports"].append({
                "statement": node_text(node, source_bytes),
                "line": node.start_point.row + 1,
            })

        if node_type in export_types:
            result["exports"].append({
                "statement": node_text(node, source_bytes),
                "line": node.start_point.row + 1,
            })

        if node_type == "ERROR" or node.is_missing:
            result["syntax_errors"].append({
                "type": node_type,
                "line": node.start_point.row + 1,
                "message": "Syntax parsing issue detected",
            })

        for child in node.children:
            walk(child)

    walk(tree.root_node)

    if language_name == "html":
        result["metrics"] = {
            "elements": sum(
                1 for node in tree.root_node.children
                if node.type == "element"
            )
        }

    elif language_name == "css":
        result["metrics"] = {
            "rules": sum(
                1 for node in tree.root_node.children
                if node.type == "rule_set"
            ),
            "at_rules": sum(
                1 for node in tree.root_node.children
                if node.type == "at_rule"
            ),
        }

    result["metrics"]["total_lines"] = len(source_code.splitlines())

    return result


def analyze_source_file(file_path: str) -> dict:
    path = Path(file_path)
    language = detect_language(str(path))

    result = {
        "file": str(path),
        "language": language,
        "functions": [],
        "classes": [],
        "imports": [],
        "exports": [],
        "syntax_errors": [],
        "metrics": {},
        "status": "unsupported",
    }

    try:
        if language == "unknown":
            return result

        if language in {
            "python",
            "javascript",
            "typescript",
            "tsx",
            "html",
            "css",
            "java",
            "c",
            "cpp",
            "go",
            "rust",
        }:
            source_code = path.read_text(encoding="utf-8")

            if language == "python":
                analysis = extract_python_structure(source_code)
                analysis["exports"] = []
                analysis["metrics"] = {
                    "total_lines": len(source_code.splitlines())
                }
            else:
                analysis = extract_generic_structure(
                    source_code,
                    language
                )

            result.update(analysis)
            result["status"] = "success"

        else:
            result["status"] = "unsupported"

    except (UnicodeDecodeError, OSError, ValueError) as error:
        result["status"] = "failed"
        result["error"] = str(error)

    return result
