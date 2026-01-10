"""API Router Configuration.

Aggregates all API endpoints and provides a single router
to be mounted in the main FastAPI application.
"""

from fastapi import APIRouter

from src.api.controllers.order_controller import router as order_router

router = APIRouter()

# Include order routes
router.include_router(order_router)


@router.get("/health")
def health_check() -> dict[str, str]:
    """Endpoint to validate if the app is working"""
    return {"status": "ok", "message": "Order System is running"}
