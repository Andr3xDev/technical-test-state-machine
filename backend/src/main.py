from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from src.controllers.router import router as api_router
from src.core.config import get_settings

settings = get_settings()

# 1. Inicializar la App
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1",
    description="API Serverless para gestión de órdenes con Máquina de Estados"
)

# 2. Configurar CORS (Vital para que el Frontend funcione)
# En producción, cambia allow_origins=["*"] por tu dominio real
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Incluir Rutas
app.include_router(api_router, prefix="/api")

# 4. Inyectar Logger en todas las peticiones (Middleware simple)


@app.middleware("http")
async def log_requests(request, call_next):
    response = await call_next(request)
    return response

# 5. El Handler para AWS Lambda
# Mangum adapta los eventos de AWS a peticiones HTTP que FastAPI entiende
handler = Mangum(app)

# Permitir ejecución local directa con: python src/main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
