
from concurrent.futures import ThreadPoolExecutor, as_completed

from .bandit_analyzer import analyze_with_bandit
from .ruff_analyzer import analyze_with_ruff
from .semgrep_analyzer import analyze_with_semgrep


def run_static_analysis(repo_path: str) -> dict:

    scanners = {
        "ruff": analyze_with_ruff,
        "bandit": analyze_with_bandit,
        "semgrep": analyze_with_semgrep
    }

    findings = []
    scanner_status = {}

    with ThreadPoolExecutor(max_workers=3) as executor:

        futures = {
            executor.submit(scanner, repo_path): name
            for name, scanner in scanners.items()
        }

        for future in as_completed(futures):

            name = futures[future]

            try:

                result = future.result()

                findings.extend(result)

                scanner_status[name] = {
                    "status": "success",
                    "findings": len(result)
                }

            except Exception as error:

                scanner_status[name] = {
                    "status": "failed",
                    "error": str(error)
                }

    return {
        "total_findings": len(findings),
        "findings": [
            finding.model_dump()
            for finding in findings
        ],
        "scanner_status": scanner_status
    }
