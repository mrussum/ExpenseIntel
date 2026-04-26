"""HTTP routes — POST /api/analyse, GET /api/policy, GET /api/health."""
import os
import time

from fastapi import APIRouter, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.models.expense import AnalyseRequest, AnalyseResponse, HealthResponse
from app.services.claude_service import ClaudeService, ClaudeServiceError
from app.services.policy_engine import PolicyEngine
from app.utils.logger import logger
from app.utils.prompt_builder import PROMPT_VERSION

router = APIRouter(prefix="/api")

# Rate limit per spec NFR + section 8.1: 30 rpm per IP (configurable).
limiter = Limiter(key_func=get_remote_address)
RATE = f"{os.getenv('RATE_LIMIT_RPM', '30')}/minute"

API_VERSION = "1.0.0"


def get_claude_service(request: Request) -> ClaudeService:
    return request.app.state.claude_service


def get_policy_engine(request: Request) -> PolicyEngine:
    return request.app.state.policy_engine


@router.post("/analyse", response_model=AnalyseResponse)
@limiter.limit(RATE)
async def analyse(request: Request, body: AnalyseRequest) -> AnalyseResponse:
    started = time.perf_counter()
    claude = get_claude_service(request)
    engine = get_policy_engine(request)

    try:
        raw_extraction = claude.extract(body.text)
        enriched = engine.apply(raw_extraction)
    except ClaudeServiceError as e:
        latency = int((time.perf_counter() - started) * 1000)
        logger.warning(
            "analyse_failed",
            extra={
                "endpoint": "/api/analyse",
                "latency_ms": latency,
                "prompt_version": PROMPT_VERSION,
                "error": str(e),
            },
        )
        return AnalyseResponse(success=False, error=str(e), latency_ms=latency)
    except Exception as e:  # last-resort safety net
        latency = int((time.perf_counter() - started) * 1000)
        logger.error(
            "analyse_unexpected",
            extra={"endpoint": "/api/analyse", "latency_ms": latency, "error": str(e)},
        )
        return AnalyseResponse(success=False, error="Internal server error", latency_ms=latency)

    latency = int((time.perf_counter() - started) * 1000)
    logger.info(
        "analyse_ok",
        extra={
            "endpoint": "/api/analyse",
            "latency_ms": latency,
            "prompt_version": PROMPT_VERSION,
            "flag_count": len(enriched.flags),
            "category": enriched.category.value,
            "confidence": enriched.confidence,
        },
    )
    return AnalyseResponse(success=True, data=enriched, latency_ms=latency)


@router.get("/policy")
async def policy(request: Request):
    engine = get_policy_engine(request)
    return engine.policy


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", version=API_VERSION)
