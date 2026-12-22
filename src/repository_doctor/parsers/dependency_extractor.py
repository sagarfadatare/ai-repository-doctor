
def extract_dependencies(analyses: list[dict]) -> dict:

    graph = {}

    for analysis in analyses:

        if analysis.get("status") != "success":
            continue

        file_name = analysis["file"]

        graph[file_name] = [
            item["statement"]
            for item in analysis["imports"]
        ]

    return graph
