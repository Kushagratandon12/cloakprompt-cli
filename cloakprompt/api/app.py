"""
FastAPI application for cloakprompt.

All endpoints use the bundled pattern configuration; custom configs are CLI-only.
"""

from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Query, Request
from scalar_fastapi import add_scalar_reference

from cloakprompt import __version__
from cloakprompt.api.schemas import (
    HealthResponse,
    PatternsResponse,
    RedactRequest,
    RedactResponse,
)
from cloakprompt.redaction import create_redactor, list_patterns, redact

router = APIRouter(prefix="/redact")


@router.get("/patterns", response_model=PatternsResponse, response_model_exclude_none=True)
def get_patterns(request: Request,
                 include_regex: bool = Query(False, description="Include raw regex strings")) -> dict:
    return list_patterns(request.app.state.redactor, include_regex=include_regex)


@router.post("/redact", response_model=RedactResponse)
def redact_text(request: Request, body: RedactRequest) -> dict:
    return redact(request.app.state.redactor, body.text, include_details=body.include_details)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redactor = create_redactor()
    yield


def create_app() -> FastAPI:
    """
    Build the FastAPI application.

    Returns:
        Configured FastAPI instance
    """
    app = FastAPI(
        title="CloakPrompt API",
        description="Redact sensitive information from text before sending to LLMs",
        version=__version__,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )

    add_scalar_reference(app, route="/docs", title="CloakPrompt API")

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse()

    app.include_router(router)
    return app
