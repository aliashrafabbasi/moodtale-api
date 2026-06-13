from fastapi import APIRouter

from schemas.health import RootResponse, HealthResponse

router = APIRouter(tags=["Health"])

API_VERSION = "1.0.0"


@router.get("/", response_model=RootResponse)
def root():
    return {
        "name": "MoodTale API",
        "version": API_VERSION,
        "docs": "/docs",
        "health": "/health",
    }


@router.get("/health", response_model=HealthResponse)
def health():
    return {
        "status": "ok",
        "service": "moodtale-api",
        "version": API_VERSION,
    }
