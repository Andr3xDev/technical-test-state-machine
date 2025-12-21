# backend/src/api/router.py
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    """Endpoint simple para verificar que la API responde"""
    return {"status": "ok", "message": "Sainapsis Order System is running"}
