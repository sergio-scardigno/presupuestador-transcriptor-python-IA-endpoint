import os
import sys
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Cargar variables de entorno primero
load_dotenv()

# Configurar logging con salida a stderr para que Docker capture los logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stderr  # Enviar logs a stderr para Docker
)

logger = logging.getLogger(__name__)

# Log de inicio
logger.info("=" * 60)
logger.info("Iniciando Presupuestador por Audio API")
logger.info("=" * 60)

# Crear aplicación FastAPI
app = FastAPI(
    title="Presupuestador por Audio API",
    description="API para transcribir audio y generar presupuestos web usando Whisper y Google Gemini",
    version="1.0.0"
)

# Configurar CORS
# Por defecto, permitir localhost y también acceso directo desde navegador
cors_origins_env = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000,http://127.0.0.1:8000")
cors_origins = [origin.strip() for origin in cors_origins_env.split(",") if origin.strip()]

logger.info(f"Configurando CORS para orígenes: {cors_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importar y registrar routers de forma segura
logger.info("Importando routers...")
try:
    from app.routers import transcribe, presupuesto
    logger.info("✓ Módulos de routers importados")
    
    # Registrar routers
    app.include_router(transcribe.router)
    app.include_router(presupuesto.router)
    logger.info("✓ Routers registrados correctamente")
    
except ImportError as e:
    logger.error(f"✗ Error de importación de routers: {e}", exc_info=True)
    logger.warning("⚠ Servidor iniciará sin endpoints de transcripción/presupuesto")
except AttributeError as e:
    logger.error(f"✗ Error de atributo al importar routers: {e}", exc_info=True)
    logger.warning("⚠ Servidor iniciará sin algunos endpoints")
except Exception as e:
    logger.error(f"✗ Error inesperado al importar routers: {e}", exc_info=True)
    logger.warning("⚠ Servidor iniciará sin algunos endpoints")


@app.get("/")
async def root():
    """
    Endpoint raíz para verificar que el servidor está funcionando.
    
    Accede a /docs para la documentación interactiva de Swagger UI.
    """
    return {
        "message": "Presupuestador por Audio API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "root": "/",
            "health": "/health",
            "docs": "/docs",
            "redoc": "/redoc",
            "transcribe": "/api/transcribe",
            "presupuesto": "/api/presupuesto"
        },
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_json": "/openapi.json"
        }
    }


@app.get("/health")
async def health_check():
    """Endpoint de health check."""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Evento de inicio de la aplicación."""
    logger.info("=" * 60)
    logger.info("Aplicación iniciada correctamente")
    logger.info("Endpoints disponibles:")
    logger.info("  - GET  /")
    logger.info("  - GET  /health")
    logger.info("  - GET  /docs (Swagger UI)")
    logger.info("  - POST /api/transcribe")
    logger.info("  - POST /api/presupuesto")
    logger.info("=" * 60)


if __name__ == "__main__":
    import uvicorn
    logger.info("Iniciando servidor Uvicorn...")
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info",
        access_log=True
    )

