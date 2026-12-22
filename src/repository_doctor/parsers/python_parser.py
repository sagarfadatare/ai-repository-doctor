
import tree_sitter_python
from tree_sitter import Language, Parser

PYTHON_LANGUAGE = Language(
    tree_sitter_python.language()
)

parser = Parser(PYTHON_LANGUAGE)


def get_node_text(node, source_code: bytes) -> str:

    return source_code[
        node.start_byte:node.end_byte
    ].decode("utf-8", errors="replace")


def extract_python_structure(source_code: str) -> dict:

    source_bytes = source_code.encode("utf-8")

    tree = parser.parse(source_bytes)

    functions = []
    classes = []
    imports = []
    syntax_errors = []

    def walk(node):

        if node.type == "function_definition":

            name_node = node.child_by_field_name("name")
            parameters_node = node.child_by_field_name(
                "parameters"
            )

            functions.append({
                "name": get_node_text(
                    name_node, source_bytes
                ) if name_node else None,

                "parameters": get_node_text(
                    parameters_node, source_bytes
                ) if parameters_node else "",

                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1
            })

        elif node.type == "class_definition":

            name_node = node.child_by_field_name("name")

            classes.append({
                "name": get_node_text(
                    name_node, source_bytes
                ) if name_node else None,

                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1
            })

        elif node.type in {
            "import_statement",
            "import_from_statement"
        }:

            imports.append({
                "statement": get_node_text(
                    node, source_bytes
                ),
                "line": node.start_point.row + 1
            })

        if node.type == "ERROR" or node.is_missing:

            syntax_errors.append({
                "type": node.type,
                "line": node.start_point.row + 1,
                "message": "Syntax parsing issue detected"
            })

        for child in node.children:
            walk(child)

    walk(tree.root_node)

    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "syntax_errors": syntax_errors
    }
