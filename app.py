
import json
import httpx
import gradio as gr


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

API_URL = (
    "http://127.0.0.1:8000"
    "/api/v1/repositories/analyze-ai"
)

REQUEST_TIMEOUT = 900


# ---------------------------------------------------------
# Report formatting
# ---------------------------------------------------------

def format_report(result: dict) -> str:
    """Convert API response into a readable Markdown report."""

    ai_report = result.get("ai_analysis", {})
    static_analysis = result.get("static_analysis", {})

    if not isinstance(ai_report, dict):
        ai_report = {}

    findings = ai_report.get("findings", [])
    agents = ai_report.get("agents", [])
    recommendations = ai_report.get("recommendations", [])

    if not isinstance(findings, list):
        findings = []

    if not isinstance(agents, list):
        agents = []

    if not isinstance(recommendations, list):
        recommendations = []

    repository = result.get("repository", "Unknown")

    output = f"""
# AI Repository Doctor

<small>Repository health analysis report</small>

---

## Repository Overview

| Metric | Result |
|---|---|
| Repository | `{repository}` |
| Static findings | {static_analysis.get("total_findings", 0)} |
| AI findings | {ai_report.get("total_findings", len(findings))} |
| Total agents | {len(agents)} |
| Successful agents | {ai_report.get("agent_success_count", 0)} |
| Failed agents | {ai_report.get("agent_failure_count", 0)} |

## Severity Breakdown

| Severity | Findings |
|---|---:|
| Critical | {ai_report.get("critical_findings", 0)} |
| High | {ai_report.get("high_findings", 0)} |
| Medium | {ai_report.get("medium_findings", 0)} |
| Low | {ai_report.get("low_findings", 0)} |
| Info | {ai_report.get("info_findings", 0)} |

## Overall Summary

{ai_report.get("overall_summary", "No summary available.")}

---

## AI Agent Results
"""

    for agent in agents:
        agent_name = agent.get("agent_name", "Unknown Agent")
        status = agent.get("status", "Unknown")
        provider = agent.get("provider_used") or "Not available"
        summary = agent.get("summary", "No summary available.")

        status_icon = "✅" if status == "success" else "⚠️"

        output += f"""

### {status_icon} {agent_name}

- **Status:** {status}
- **Provider:** {provider}

{summary}

"""

    output += "\n---\n\n## Detailed Findings\n"

    if not findings:
        output += "\nNo AI findings were reported.\n"

    for index, finding in enumerate(findings, start=1):

        severity = str(
            finding.get("severity", "info")
        ).upper()

        severity_icons = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🔵",
            "INFO": "⚪",
        }

        icon = severity_icons.get(severity, "⚪")

        output += f"""

### {index}. {icon} {finding.get("title", "Untitled finding")}

| Property | Details |
|---|---|
| Severity | **{severity}** |
| File | `{finding.get("file") or "Not specified"}` |
| Line | {finding.get("line") or "Not specified"} |
| Confidence | {finding.get("confidence", 0.8)} |
| Source agent | {finding.get("source_agent", "Unknown")} |
| Provider | {finding.get("provider_used") or "Unknown"} |

**Description**

{finding.get("description", "No description available.")}

**Recommendation**

{finding.get("recommendation", "No recommendation available.")}

---
"""

    output += "\n## Recommendations\n"

    if recommendations:
        for recommendation in recommendations:
            output += f"\n- {recommendation}"
    else:
        output += "\nNo recommendations available."

    return output


# ---------------------------------------------------------
# Repository analysis
# ---------------------------------------------------------

def analyze_repository(repo_url, progress=gr.Progress()):
    """Call FastAPI and provide visible progress updates."""

    if not repo_url or not repo_url.strip():

        yield (
            "⚠️ Please enter a GitHub repository URL.",
            ""
        )
        return

    repo_url = repo_url.strip()

    if not (
        repo_url.startswith("https://github.com/")
        or repo_url.startswith("http://github.com/")
    ):
        yield (
            "⚠️ Please enter a valid GitHub repository URL.",
            ""
        )
        return

    progress(0, desc="Connecting to repository analyzer...")

    yield (
        "⏳ Analysis started. This may take approximately 5 minutes. "
        "Please keep this page open.",
        ""
    )

    try:
        with httpx.Client(
            timeout=httpx.Timeout(
                REQUEST_TIMEOUT,
                connect=20.0
            )
        ) as client:

            progress(
                0.15,
                desc="Sending repository for analysis..."
            )

            response = client.post(
                API_URL,
                json={
                    "repository_url": repo_url
                }
            )

            response.raise_for_status()

            progress(
                0.90,
                desc="Preparing AI analysis report..."
            )

            result = response.json()

            if not isinstance(result, dict):
                raise ValueError(
                    "Invalid response received from backend."
                )

            report = format_report(result)

            progress(
                1.0,
                desc="Analysis completed!"
            )

            yield (
                "✅ Repository analysis completed successfully!",
                report
            )

    except httpx.TimeoutException:

        yield (
            "⏱️ Analysis request timed out. "
            "Please check the FastAPI backend logs.",
            ""
        )

    except httpx.ConnectError:

        yield (
            "❌ Cannot connect to the FastAPI backend. "
            "Make sure the backend is running on port 8000.",
            ""
        )

    except httpx.HTTPStatusError as error:

        error_details = error.response.text[:1500]

        yield (
            f"❌ Backend returned HTTP "
            f"{error.response.status_code}. "
            f"Details: {error_details}",
            ""
        )

    except Exception as error:

        yield (
            f"❌ Analysis failed: {type(error).__name__}: {error}",
            ""
        )



# ---------------------------------------------------------
# Gradio dashboard - Original dark UI
# ---------------------------------------------------------

CUSTOM_CSS = """
#main-title {
    text-align: left;
}

#analyze-button button {
    background: #df6024 !important;
    color: white !important;
    border: none !important;
    font-weight: 600 !important;
    min-height: 44px;
}

#analyze-button button:hover {
    background: #c95019 !important;
}

#status-box {
    border-radius: 8px;
}
"""

with gr.Blocks(
    title="AI Repository Doctor",
    css=CUSTOM_CSS
) as demo:

    gr.Markdown(
        """
# 🩺 AI Repository Doctor

### Your AI-powered GitHub repository health analyzer

Analyze repository architecture, code quality, security,
testing maturity and documentation using five AI agents.
""",
        elem_id="main-title"
    )

    gr.Markdown("---")

    with gr.Group():

        repo_url = gr.Textbox(
            label="GitHub Repository URL",
            placeholder="https://github.com/username/repository",
            value="",
            lines=1
        )

        analyze_button = gr.Button(
            "🚀 Analyze Repository",
            variant="primary",
            elem_id="analyze-button",
            size="lg"
        )

    gr.Markdown(
        """
**Analysis information:** Repository ingestion, static analysis
and five AI agents may take approximately five minutes.
Please keep the page open while analysis is running.
"""
    )

    gr.Markdown("---")

    status_output = gr.Markdown(
        value="Ready to analyze your GitHub repository.",
        elem_id="status-box"
    )

    report_output = gr.Markdown(
        value="Your repository report will appear here.",
        container=True
    )

    analyze_button.click(
        fn=analyze_repository,
        inputs=[repo_url],
        outputs=[status_output, report_output],
        show_progress="full"
    )

    repo_url.submit(
        fn=analyze_repository,
        inputs=[repo_url],
        outputs=[status_output, report_output],
        show_progress="full"
    )


# ---------------------------------------------------------
# Launch application
# ---------------------------------------------------------

if __name__ == "__main__":

    demo.queue(default_concurrency_limit=2)

    demo.launch(
        server_name="127.0.0.1",
        server_port=7860
    )
