# backend/src/api/router.py
from fastapi import APIRouter

from backend.src.controllers.order_controller import router as order_router

router = APIRouter()

# Include order routes
router.include_router(order_router)


@router.get("/health")
def health_check() -> dict[str, str]:
    """Endpoint simple para verificar que la API responde"""
    return {"status": "ok", "message": "Sainapsis Order System is running"}
