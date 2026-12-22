
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from configs.settings import settings
from src.repository_doctor.agents.orchestrator import (
    analyze_repository_with_agents,
)
from src.repository_doctor.analyzers.static_analysis_engine import (
    run_static_analysis,
)
from src.repository_doctor.ingestion.repository_loader import (
    ingest_repository,
)
from src.repository_doctor.parsers.repository_analyzer import (
    analyze_repository_structure,
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered repository analysis platform.",
    version="0.3.0",
)


class RepositoryRequest(BaseModel):
    repository_url: HttpUrl


@app.post("/api/v1/repositories/analyze-ai")
def analyze_with_ai(request: RepositoryRequest):

    try:
        # Step 1: Repository ingestion
        ingestion = ingest_repository(
            str(request.repository_url)
        )

        # Step 2: Static analysis
        static_result = run_static_analysis(
            ingestion["repository_path"]
        )

        # Step 3: Repository code intelligence
        code_structure = analyze_repository_structure(
            repository_path=ingestion["repository_path"],
            files=ingestion["files"],
        )

        logger.info(
            "Code intelligence completed for %s",
            ingestion["summary"]["repository"],
        )

        # Step 4: Five AI agents
        report = analyze_repository_with_agents(
            repository=ingestion["summary"]["repository"],
            repository_path=ingestion["repository_path"],
            repository_summary=ingestion["summary"],
            static_findings=static_result["findings"],
            code_structure=code_structure,
        )

        # Step 5: Combined response
        return {
            "status": "completed",
            "repository": ingestion["summary"]["repository"],
            "repository_summary": ingestion["summary"],
            "static_analysis": {
                "total_findings": static_result["total_findings"],
                "scanner_status": static_result["scanner_status"],
                "findings": static_result["findings"],
            },
            "code_intelligence": {
                "total_files_analyzed": code_structure["total_files_analyzed"],
                "python_files_analyzed": code_structure["python_files_analyzed"],
                "total_functions": code_structure["total_functions"],
                "total_classes": code_structure["total_classes"],
                "total_imports": code_structure["total_imports"],
                "total_syntax_errors": code_structure["total_syntax_errors"],
                "language_counts": code_structure["language_counts"],
            },
            "ai_analysis": report,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        logger.exception("AI repository analysis failed")

        raise HTTPException(
            status_code=500,
            detail="AI repository analysis failed.",
        )


@app.post("/api/v1/repositories/analyze-static")
def analyze_static(request: RepositoryRequest):

    try:
        result = ingest_repository(
            str(request.repository_url)
        )

        analysis = run_static_analysis(
            result["repository_path"]
        )

        return {
            "repository": result["summary"]["repository"],
            "analysis": analysis,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        logger.exception("Static analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Static analysis failed.",
        )


@app.get("/api/v1/health")
def health_check():

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }


@app.post("/api/v1/repositories/ingest")
def ingest(request: RepositoryRequest):

    try:
        result = ingest_repository(
            str(request.repository_url)
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        logger.exception("Repository ingestion failed")

        raise HTTPException(
            status_code=500,
            detail="Repository ingestion failed.",
        )
