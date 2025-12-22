from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from src.controllers.router import router as api_router
from src.core.config import get_settings
from src.core.error_handler import register_exception_handlers

settings = get_settings()

# Start app
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1",
    description="API State Machine for an Order System",
)

# Register global exception handlers
register_exception_handlers(app)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Incluir Rutas
app.include_router(api_router, prefix="/api")

# Logger to requests


@app.middleware("http")
async def log_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    return response

# AWS Handler
handler = Mangum(app)

# Run app
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
