"""FastAPI application factory — wires routes, CORS, rate limiting, services."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.routes.analyse import router as analyse_router, limiter
from app.services.claude_service import ClaudeService
from app.services.policy_engine import PolicyEngine
from app.utils.logger import logger


def _resolve_policy_path() -> str:
    env_path = os.getenv("POLICY_CONFIG_PATH")
    if env_path:
        return env_path
    here = Path(__file__).resolve().parent
    return str(here / "config" / "policy.json")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Policy engine — always loaded.
    app.state.policy_engine = PolicyEngine(_resolve_policy_path())

    # Claude service — only construct if a key is present, otherwise leave None
    # so that tests using TestClient with overrides can inject their own.
    if os.getenv("ANTHROPIC_API_KEY"):
        app.state.claude_service = ClaudeService()
    else:
        logger.warning("anthropic_api_key_missing")
        app.state.claude_service = None

    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="ExpenseIntel API",
        version="1.0.0",
        description="AI-powered expense extraction and policy enforcement.",
        lifespan=lifespan,
    )

    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.include_router(analyse_router)

    @app.middleware("http")
    async def request_log(request: Request, call_next):
        response = await call_next(request)
        logger.info(
            "request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
            },
        )
        return response

    return app


app = create_app()
