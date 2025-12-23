from fastapi import APIRouter

from .order_controller import router as order_router

router = APIRouter()

# Include order routes
router.include_router(order_router)


@router.get("/health")
def health_check() -> dict[str, str]:
    """Endpoint to validate if the app is working"""
    return {"status": "ok", "message": "Order System is running"}
