# 🩺 AI Repository Doctor

### AI-Powered GitHub Repository Health Analyzer

Analyze, inspect and improve your GitHub repositories using multiple AI agents, static analysis tools and automated code intelligence.

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Gradio](https://img.shields.io/badge/UI-Gradio-orange.svg)](https://www.gradio.app/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-purple.svg)](https://www.langchain.com/langgraph)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📌 About the Project

**AI Repository Doctor** is an AI-powered repository analysis platform designed to help developers understand the health, quality, security and maintainability of their GitHub projects.

It combines traditional static analysis with multiple AI agents to examine repository structure, programming languages, dependencies, documentation, testing maturity and potential security weaknesses.

Instead of relying on a single AI model, the platform uses a multi-agent architecture built with **LangGraph**. Each agent has a specialized responsibility and contributes its findings to a consolidated repository health report.

The system also supports multiple LLM providers, allowing the application to use NVIDIA, Google Gemini and locally hosted Ollama models through a common provider interface.

### What problem does it solve?

Developers often need multiple tools to understand the quality of a software repository:

- Static analysis tools identify code-level issues.
- Security scanners identify potential vulnerabilities.
- Developers manually inspect architecture and dependencies.
- Testing gaps require separate investigation.
- Documentation quality is often overlooked.

AI Repository Doctor brings these analysis activities together in one application.

---

## 🎯 Project Objectives

1. Automate GitHub repository analysis.
2. Identify potential code quality and security issues.
3. Understand repository architecture and dependencies.
4. Evaluate testing maturity.
5. Review README and technical documentation.
6. Support multiple programming languages.
7. Analyze Jupyter Notebook code and Markdown cells.
8. Use multiple specialized AI agents for repository analysis.
9. Combine static analysis and AI-generated findings.
10. Generate a consolidated, actionable analysis report.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| GitHub Integration | Accepts GitHub repository URLs for analysis. |
| Repository Ingestion | Downloads and processes repository contents. |
| Multi-language Parsing | Uses Tree-sitter to inspect supported programming languages. |
| Notebook Analysis | Extracts code cells, Markdown cells and output metadata. |
| Static Analysis | Integrates Ruff, Bandit and Semgrep. |
| Multi-Agent AI | Uses five specialized AI agents. |
| LLM Provider Routing | Supports NVIDIA, Gemini and Ollama. |
| Fallback Mechanism | Attempts alternative providers when a provider fails, when fallback is enabled. |
| Context Management | Divides large repository context into manageable chunks. |
| Finding Validation | Uses Pydantic schemas to validate AI findings. |
| Finding Deduplication | Removes duplicate findings across context chunks. |
| Severity Classification | Groups findings by critical, high, medium, low and informational severity. |
| Interactive Dashboard | Presents analysis through a Gradio interface. |
| REST API | Exposes repository analysis through FastAPI. |

---

## 🏗️ System Architecture

The application follows a modular architecture with separate components for repository ingestion, code intelligence, static analysis, AI orchestration and reporting.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    A[Developer] --> B[Gradio Dashboard]
    B --> C[FastAPI Backend]

    C --> D[GitHub Repository Ingestion]

    D --> E[Repository Loader]
    E --> F[File Filtering]
    F --> G[Repository Analyzer]

    G --> H[Tree-sitter Parser]
    G --> I[Jupyter Notebook Parser]
    G --> J[Dependency Extractor]

    G --> K[Static Analysis Engine]

    K --> L[Ruff]
    K --> M[Bandit]
    K --> N[Semgrep]

    H --> O[Repository Context]
    I --> O
    J --> O
    K --> O

    O --> P[Context Manager]
    P --> Q[LangGraph Orchestrator]

    Q --> R[Architecture Agent]
    Q --> S[Code Quality Agent]
    Q --> T[Security Agent]
    Q --> U[Testing Agent]
    Q --> V[Documentation Agent]

    R --> W[Finding Aggregator]
    S --> W
    T --> W
    U --> W
    V --> W

    W --> X[Final Analysis Report]
    X --> B
```

### Architecture Explanation

**1. Frontend Layer**

The Gradio dashboard provides the user interface where developers enter a GitHub repository URL and view the generated report.

**2. API Layer**

FastAPI receives the repository URL and coordinates the analysis workflow.

**3. Repository Ingestion Layer**

The ingestion component:

- Validates GitHub repository URLs.
- Retrieves repository metadata.
- Downloads the repository archive.
- Filters unnecessary files and directories.
- Prepares repository contents for analysis.

**4. Code Intelligence Layer**

Tree-sitter analyzes supported source files and extracts information such as:

- Functions.
- Classes.
- Imports.
- Exports.
- Syntax errors.
- Basic code metrics.

The notebook parser separately extracts Jupyter Notebook code and Markdown cells.

**5. Static Analysis Layer**

The static analysis engine runs Ruff, Bandit and Semgrep to identify potential code quality and security issues.

**6. Context Management Layer**

Repository information is structured and divided into smaller JSON context chunks to make analysis more manageable.

**7. AI Orchestration Layer**

LangGraph coordinates five specialized agents and maintains their results in a shared workflow state.

**8. Reporting Layer**

The aggregator combines agent findings, validates severity and confidence information, removes duplicate findings and prepares the final report.

---

## 🤖 Multi-Agent Architecture

The project uses five specialized AI agents.

Each agent receives repository context and its own system prompt.

### 1. Architecture Agent

**Responsibility:** Understand repository structure and software architecture.

Analyzes:

- Project organization.
- Module separation.
- Dependency relationships.
- Architectural weaknesses.
- Scalability.
- Maintainability.

**Example output:**

- Missing separation of responsibilities.
- Unclear module organization.
- Potential architectural improvements.

### 2. Code Quality Agent

**Responsibility:** Evaluate code quality and maintainability.

Analyzes:

- Maintainability.
- Code complexity.
- Unused imports.
- Naming conventions.
- Repeated code patterns.
- Static analysis findings.

**Example output:**

- Unused imports.
- Repeated implementation patterns.
- Maintainability improvements.

### 3. Security Agent

**Responsibility:** Identify potential security weaknesses.

Uses findings from Bandit and Semgrep along with repository context.

Analyzes:

- Potentially unsafe functions.
- Input validation.
- Sensitive information handling.
- Security-related coding practices.
- Remediation recommendations.

Scanner findings are treated as potential issues, not automatically as proven exploits.

### 4. Testing Agent

**Responsibility:** Evaluate repository testing maturity.

Analyzes:

- Test directory structure.
- Existing test files.
- Testing frameworks.
- Potential testing gaps.
- Suggested unit and integration tests.

It does not claim test coverage percentages without actual coverage data.

### 5. Documentation Agent

**Responsibility:** Evaluate technical documentation.

Analyzes:

- README completeness.
- Installation instructions.
- API documentation.
- Configuration instructions.
- Developer documentation.

It uses available repository inventory and documentation context to support its findings.

### Multi-Agent Workflow Diagram

```mermaid
flowchart TD
    A[Repository Context] --> B[LangGraph Orchestrator]

    B --> C[Architecture Agent]
    C --> D[Code Quality Agent]
    D --> E[Security Agent]
    E --> F[Testing Agent]
    F --> G[Documentation Agent]

    G --> H[Finding Aggregator]

    H --> I[Deduplication]
    I --> J[Severity Normalization]
    J --> K[Final Report]
```

The current workflow executes agents sequentially to reduce simultaneous LLM request pressure and improve compatibility with provider limits.

---

## 🧠 LLM Integration

AI Repository Doctor uses a provider-independent LLM architecture.

Instead of directly connecting every agent to a specific model, the application uses a common provider router.

### Supported Providers

| Provider | Integration | Role |
|---|---|---|
| NVIDIA | NVIDIA inference API | Configurable primary or fallback provider |
| Google Gemini | Gemini API | Configurable primary or fallback provider |
| Ollama | Local OpenAI-compatible API | Local inference and fallback |

### Provider Architecture

```mermaid
flowchart TD
    A[AI Agent] --> B[LLM Provider Router]

    B --> C[Provider Selection]

    C --> D[NVIDIA Provider]
    C --> E[Gemini Provider]
    C --> F[Ollama Provider]

    D --> G[LLM Response]
    E --> G
    F --> G

    G --> H[Agent Response Processing]
```

### Provider Fallback Mechanism

The provider router:

1. Reads the configured primary provider.
2. Checks provider availability.
3. Attempts the selected provider.
4. Marks failed providers with a configurable cooldown.
5. Attempts another configured provider when fallback is enabled.
6. Returns the response and provider name.
7. Reports an error if all available providers fail.

### Example Configuration

The following values illustrate the configuration structure. Actual API credentials should be supplied through your local `.env` file.

```env
# Application
APP_NAME=AI Repository Doctor
APP_ENV=development
DEBUG=True

# LLM Configuration
LLM_PRIMARY_PROVIDER=nvidia
LLM_FALLBACK_ENABLED=True

# NVIDIA
NVIDIA_API_KEY=your_nvidia_api_key
NVIDIA_MODEL=nvidia/nemotron-3.5-bolt-e4b

# Gemini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_gemini_model

# Ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=qwen3:4b-instruct

# Repository Configuration
GITHUB_TOKEN=your_github_token

# Provider Cooldown
PROVIDER_COOLDOWN_SECONDS=120
```

**Security:** Never commit `.env` or API credentials to GitHub. Use `.env.example` with placeholder values.

---

## 🔍 Static Analysis Integration

The platform integrates three static analysis tools.

### Ruff

Used for Python linting and code quality checks.

Identifies issues such as:

- Unused imports.
- Undefined names.
- Style violations.
- Common Python code problems.

### Bandit

Used for Python security analysis.

Helps identify potentially unsafe coding patterns and security-related issues.

### Semgrep

Used for pattern-based static analysis.

Helps identify suspicious code patterns and potential security weaknesses.

### Static Analysis Workflow

```mermaid
flowchart TD
    A[Repository Source Files] --> B[Static Analysis Engine]

    B --> C[Ruff Analyzer]
    B --> D[Bandit Analyzer]
    B --> E[Semgrep Analyzer]

    C --> F[Finding Normalization]
    D --> F
    E --> F

    F --> G[Severity Classification]
    G --> H[AI Agent Context]
```

Static scanner results are normalized before being supplied to the relevant AI agents.

---

## 🌐 Multi-Language Code Intelligence

The project uses Tree-sitter grammar packages to parse supported source languages.

Current parser integrations include:

| Language | File Extensions |
|---|---|
| Python | `.py` |
| JavaScript | `.js`, `.jsx`, `.mjs`, `.cjs` |
| TypeScript | `.ts`, `.tsx` |
| HTML | `.html`, `.htm` |
| CSS | `.css` |
| Java | `.java` |
| C | `.c`, `.h` |
| C++ | `.cpp`, `.cc`, `.cxx`, `.hpp` |
| Go | `.go` |
| Rust | `.rs` |

Additional file types can be detected by the language detector, but detection does not necessarily mean that a dedicated Tree-sitter parser is available.

### Code Parsing Workflow

```mermaid
flowchart TD
    A[Repository Files] --> B[Language Detector]

    B --> C{Supported Parser?}

    C -->|Yes| D[Tree-sitter Parser]
    C -->|Notebook| E[Jupyter Parser]
    C -->|No| F[Unsupported File Tracking]

    D --> G[Extract Functions]
    D --> H[Extract Classes]
    D --> I[Extract Imports]
    D --> J[Detect Syntax Errors]

    E --> K[Extract Code Cells]
    E --> L[Extract Markdown Cells]
    E --> M[Extract Output Metadata]

    G --> N[Repository Structure]
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

---

## 📓 Jupyter Notebook Analysis

AI Repository Doctor includes dedicated notebook analysis using `nbformat`.

For `.ipynb` files, it extracts:

- Number of code cells.
- Number of Markdown cells.
- Code cell source.
- Markdown documentation.
- Function definitions.
- Class definitions.
- Import statements.
- Syntax parsing issues.
- Execution counts.
- Output counts and output types.

Notebook content is included in the context management process, allowing AI agents to review notebook code and documentation.

The parser extracts output metadata; it does not execute notebook cells.

---

## 📦 Context Management

Large repositories can contain thousands of files and substantial amounts of source code.

Sending all repository information in a single LLM request can cause context-window and token-limit problems.

To address this, the project uses a context manager.

### Context Management Workflow

```mermaid
flowchart TD
    A[Repository Analysis Data] --> B[Context Manager]

    B --> C[Repository Metadata]
    B --> D[Static Findings]
    B --> E[Source File Structures]
    B --> F[Notebook Cells]
    B --> G[Dependency Information]

    C --> H[Context Unit Preparation]
    D --> H
    E --> H
    F --> H
    G --> H

    H --> I[JSON Context Chunks]
    I --> J[Agent Processing]
    J --> K[Combined Agent Results]
```

### Key Capabilities

- Builds structured JSON context.
- Separates repository information into manageable chunks.
- Preserves file and cell references.
- Filters static findings for relevant agents.
- Avoids cutting JSON objects arbitrarily.
- Handles notebook content as separate context units.

The current default chunk-size limit is 12,000 characters.

---

## 📊 Finding Aggregation and Validation

After the five agents finish their analysis, the aggregator combines their results.

The aggregation process includes:

1. Collecting individual agent results.
2. Combining findings and recommendations.
3. Normalizing severity values.
4. Validating confidence values.
5. Preserving source-agent attribution.
6. Preserving provider attribution.
7. Deduplicating findings.
8. Producing the consolidated report.

### Finding Data Structure

An AI finding contains fields such as:

```json
{
  "title": "Potential code quality issue",
  "severity": "medium",
  "description": "Explanation of the identified issue.",
  "file": "src/example.py",
  "line": 15,
  "recommendation": "Suggested improvement.",
  "evidence": "Repository evidence.",
  "confidence": 0.85
}
```

Pydantic models are used to validate the structure of agent findings and results.

### Severity Levels

| Severity | Meaning |
|---|---|
| Critical | Serious issue requiring immediate review |
| High | Important issue requiring attention |
| Medium | Moderate issue that should be addressed |
| Low | Minor improvement or concern |
| Info | Informational observation |

AI-generated findings are recommendations for developer review and should not automatically be treated as confirmed defects.

---

## 🖥️ Application Interface

The frontend is built using Gradio.

### Dashboard Capabilities

- Enter a GitHub repository URL.
- Start repository analysis.
- Display request progress and loading feedback.
- View repository overview.
- View static analysis results.
- View AI agent execution summary.
- View severity breakdown.
- Review detailed findings.
- Review recommendations.

### User Workflow

```mermaid
flowchart TD
    A[Open Dashboard] --> B[Enter GitHub Repository URL]
    B --> C[Click Analyze Repository]
    C --> D[Display Loading Status]
    D --> E[Send API Request]
    E --> F[Run Repository Analysis]
    F --> G[Run Five AI Agents]
    G --> H[Aggregate Findings]
    H --> I[Generate Final Report]
    I --> J[Display Report in Gradio]
```

Repository analysis may take several minutes depending on repository size, model availability and provider response times.

---

## 🔌 API Integration

The backend is developed using FastAPI.

### Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Check API health |
| POST | `/api/v1/repositories/ingest` | Ingest a GitHub repository |
| POST | `/api/v1/repositories/analyze-ai` | Run complete repository analysis |

### Health Check

```http
GET /api/v1/health
```

### Repository Ingestion

```http
POST /api/v1/repositories/ingest
Content-Type: application/json
```

Example request:

```json
{
  "repository_url": "https://github.com/username/repository"
}
```

### Complete AI Analysis

```http
POST /api/v1/repositories/analyze-ai
Content-Type: application/json
```

Example request:

```json
{
  "repository_url": "https://github.com/username/repository"
}
```

The analysis endpoint coordinates repository ingestion, code intelligence, static analysis, AI agents and report aggregation.

### API Documentation

When the FastAPI backend is running, interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Frontend | Gradio |
| Backend | FastAPI |
| API Client | HTTPX |
| AI Orchestration | LangGraph |
| LLM Providers | NVIDIA, Google Gemini, Ollama |
| Code Parsing | Tree-sitter |
| Notebook Parsing | nbformat |
| Static Analysis | Ruff, Bandit, Semgrep |
| Data Validation | Pydantic |
| Configuration | Pydantic Settings |
| Testing | Pytest |
| Version Control | Git and GitHub |

---

## 📁 Project Structure

The following is a representative structure of the current application.

```text
ai-repository-doctor/
│
├── app.py
├── requirements.txt
├── README.md
├── .env
├── .env.example
├── .gitignore
├── pytest.ini
│
├── configs/
│   ├── __init__.py
│   └── settings.py
│
├── src/
│   └── repository_doctor/
│       │
│       ├── api/
│       │   ├── __init__.py
│       │   └── main.py
│       │
│       ├── ingestion/
│       │   ├── github_client.py
│       │   ├── file_filter.py
│       │   ├── repository_metadata.py
│       │   └── repository_loader.py
│       │
│       ├── parsers/
│       │   ├── language_detector.py
│       │   ├── python_parser.py
│       │   ├── tree_sitter_parser.py
│       │   ├── dependency_extractor.py
│       │   └── notebook_parser.py
│       │
│       ├── analyzers/
│       │   ├── base.py
│       │   ├── ruff_analyzer.py
│       │   ├── bandit_analyzer.py
│       │   ├── semgrep_analyzer.py
│       │   └── static_analysis_engine.py
│       │
│       ├── agents/
│       │   ├── state.py
│       │   ├── schemas.py
│       │   ├── prompts.py
│       │   ├── context_manager.py
│       │   ├── agent_nodes.py
│       │   ├── aggregator.py
│       │   └── orchestrator.py
│       │
│       ├── llm/
│       │   ├── base.py
│       │   ├── nvidia_provider.py
│       │   ├── gemini_provider.py
│       │   ├── ollama_provider.py
│       │   └── provider_router.py
│       │
│       └── scoring/
│           └── severity.py
│
└── tests/
    ├── test_agents.py
    ├── test_aggregator_validation.py
    ├── test_context_manager.py
    ├── test_health.py
    ├── test_ingestion.py
    ├── test_multilanguage_parser.py
    ├── test_notebook_agent_context.py
    ├── test_notebook_parser.py
    ├── test_orchestrator.py
    ├── test_parser.py
    ├── test_provider_router.py
    ├── test_repository_analyzer.py
    └── test_static_analysis.py
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.12
- Git
- Ollama (optional, for local inference)
- NVIDIA API credentials (optional)
- Gemini API credentials (optional)

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-repository-doctor.git

cd ai-repository-doctor
```

Replace `YOUR_USERNAME` with the actual GitHub username.

### Step 2: Create a virtual environment

Windows:

```powershell
python -m venv venv

venv\Scripts\activate
```

Linux or macOS:

```bash
python3 -m venv venv

source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.

Configure the LLM provider settings and API credentials according to the configuration example above.

### Step 5: Configure Ollama (optional)

Install Ollama and download a supported model.

Example:

```bash
ollama pull qwen3:4b-instruct
```

Start Ollama:

```bash
ollama serve
```

Check available models:

```bash
ollama list
```

### Step 6: Start FastAPI

Open the first terminal:

```bash
uvicorn src.repository_doctor.api.main:app --reload --host 127.0.0.1 --port 8000
```

Check:

```text
http://127.0.0.1:8000/docs
```

### Step 7: Start Gradio

Open a second terminal:

```bash
python app.py
```

Open the dashboard:

```text
http://127.0.0.1:7860
```

### Step 8: Analyze a GitHub repository

1. Open the Gradio dashboard.
2. Enter a public GitHub repository URL.
3. Click **Analyze Repository**.
4. Wait for repository ingestion and analysis.
5. Review the generated repository health report.

---

## 🧪 Testing

The project uses Pytest for automated testing.

Run all non-integration tests:

```bash
python -m pytest tests/ -v -m "not integration"
```

Run a specific test:

```bash
python -m pytest tests/test_agents.py -v
```

Run the complete suite, including integration tests:

```bash
python -m pytest tests/ -v
```

Integration tests may require external API credentials and reachable LLM providers.

### Current Test Milestone

The project has reached the following confirmed test milestone:

```text
36 passed, 1 deselected
```

This result represents the non-integration test suite at the time of that milestone, not a guarantee that every external provider integration is currently available.

---

## 🔐 Security Considerations

Security is an important part of repository analysis.

The project follows these practices:

- API credentials are configured through environment variables.
- `.env` should not be committed to version control.
- Repository files are filtered before analysis.
- Static security findings are treated as potential issues.
- AI agents are instructed not to reproduce actual secret values.
- Findings include evidence and source attribution where available.

**Important:** Repository analysis should be performed on trusted or authorized repositories. Static analysis and AI recommendations do not replace professional security review.

---

## 🚧 Current Limitations

The project is under active development.

Current limitations include:

1. AI analysis time depends on repository size and LLM provider latency.
2. Some detected file types do not yet have dedicated Tree-sitter parsers.
3. AI-generated findings can contain inaccurate interpretations and require developer verification.
4. Provider availability depends on API access, quotas and model availability.
5. The current agent workflow executes sequentially.
6. Notebook outputs are inspected through metadata rather than executing notebook cells.
7. The application currently uses a local development API and dashboard configuration.

---

## 🗺️ Future Improvements

Potential future development areas include:

- Retrieval-Augmented Generation (RAG) for repository-aware analysis.
- Vector database integration for code retrieval.
- Improved dependency and call-graph analysis.
- More programming-language parsers.
- More detailed security analysis.
- Repository health scoring.
- Exportable PDF and HTML reports.
- Historical repository analysis.
- CI/CD integration.
- GitHub Actions integration.
- Containerized deployment.
- Deployment to Hugging Face Spaces.

These are future improvements and are not represented as completed functionality.

---

## 👨‍💻 Development Philosophy

AI Repository Doctor is designed around several engineering principles:

- **Modularity:** Separate repository ingestion, parsing, analysis and reporting.
- **Provider Independence:** Avoid coupling agents to a single LLM provider.
- **Specialization:** Give each AI agent a focused responsibility.
- **Validation:** Validate structured outputs before aggregation.
- **Scalability:** Use context chunking to manage larger repositories.
- **Maintainability:** Keep components independently testable.
- **Transparency:** Preserve finding severity, confidence and agent attribution.

---

## 🤝 Contributing

Contributions, suggestions and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a new feature branch.
3. Implement your changes.
4. Add or update relevant tests.
5. Run the test suite.
6. Submit a pull request.

Example:

```bash
git checkout -b feature/your-feature

git add .

git commit -m "Add: your feature description"

git push origin feature/your-feature
```

---

## 📄 License

This project is intended to be distributed under the MIT License.

Add a `LICENSE` file containing the MIT License before publishing under that license.

---

## 👨‍💻 Author

**Sagar Fadatare**

GitHub: [@sagarfadatare](https://github.com/sagarfadatare)

LinkedIn: [Sagar Fadatare](https://www.linkedin.com/in/sagar-fadatare-12a28837a/)

---

## ⭐ Support

If you find this project useful, consider giving it a star on GitHub.

Your feedback, suggestions and contributions are appreciated.

**AI Repository Doctor — Making repository analysis smarter with AI, automation and multi-agent intelligence.** 🩺🚀