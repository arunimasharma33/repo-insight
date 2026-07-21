import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.db import init_db
from app.routers import analyze, auth, compare, docs, history, qa
from app.services.github_service import GitHubRateLimitError, InvalidRepoUrlError
from app.services.mistral_client import MistralNotConfiguredError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("repo_insight")

settings = get_settings()

app = FastAPI(
    title="Repo Insight AI",
    description="Agent-driven, LLM-powered GitHub repository analysis.",
    version="1.0.0",
)


@app.on_event("startup")
async def on_startup():
    init_db()


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze.router)
app.include_router(qa.router)
app.include_router(compare.router)
app.include_router(docs.router)
app.include_router(auth.router)
app.include_router(history.router)


@app.exception_handler(MistralNotConfiguredError)
async def mistral_not_configured_handler(request: Request, exc: MistralNotConfiguredError):
    return JSONResponse(
        status_code=503,
        content={
            "error": "mistral_not_configured",
            "message": str(exc),
        },
    )


@app.exception_handler(InvalidRepoUrlError)
async def invalid_repo_url_handler(request: Request, exc: InvalidRepoUrlError):
    return JSONResponse(
        status_code=400,
        content={
            "error": "invalid_repo_url",
            "message": str(exc),
        },
    )


@app.exception_handler(GitHubRateLimitError)
async def github_rate_limit_handler(request: Request, exc: GitHubRateLimitError):
    return JSONResponse(
        status_code=429,
        content={
            "error": "github_rate_limited",
            "message": str(exc),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "message": "Something went wrong processing your request."},
    )


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "mistral_configured": settings.mistral_configured,
    }
