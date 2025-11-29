import os
import sys
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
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


def custom_openapi():
    """
    Personaliza el schema OpenAPI para asegurar que los endpoints de API requieran autenticación.
    FastAPI genera automáticamente el esquema de seguridad cuando usamos Security(APIKeyHeader),
    pero necesitamos asegurarnos de que se aplique correctamente a los endpoints de API.
    """
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # FastAPI ya debería haber generado el esquema de seguridad automáticamente
    # Solo necesitamos asegurarnos de que los endpoints de API lo tengan aplicado
    # Buscar el nombre del esquema de seguridad generado automáticamente
    security_schemes = openapi_schema.get("components", {}).get("securitySchemes", {})
    
    # Si no hay esquema de seguridad, crearlo manualmente
    if not security_schemes:
        if "components" not in openapi_schema:
            openapi_schema["components"] = {}
        if "securitySchemes" not in openapi_schema["components"]:
            openapi_schema["components"]["securitySchemes"] = {}
        openapi_schema["components"]["securitySchemes"]["APIKeyHeader"] = {
            "type": "apiKey",
            "name": "x-api-key",
            "in": "header",
            "description": "Token configurado en API_ACCESS_TOKEN. Requerido para todos los endpoints de API.",
        }
        security_scheme_name = "APIKeyHeader"
    else:
        # Usar el primer esquema de seguridad encontrado (generado por FastAPI)
        security_scheme_name = list(security_schemes.keys())[0]

    # Aplicar seguridad solo a endpoints de API (/api/*)
    # Esto hará que los candados aparezcan cerrados en Swagger UI
    for path, path_data in openapi_schema.get("paths", {}).items():
        if path.startswith("/api/"):
            for method, operation in path_data.items():
                if isinstance(operation, dict) and method.lower() in ["get", "post", "put", "delete", "patch", "options", "head"]:
                    # Asegurar que el security esté configurado (puede que FastAPI ya lo haya hecho)
                    if "security" not in operation or not operation["security"]:
                        operation["security"] = [{security_scheme_name: []}]
                    else:
                        # Si ya existe, asegurarse de que incluya nuestro esquema
                        security_list = operation["security"]
                        if not any(security_scheme_name in sec for sec in security_list):
                            security_list.append({security_scheme_name: []})

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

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
    from app.routers import transcribe, presupuesto, convert_image
    logger.info("✓ Módulos de routers importados")
    
    # Registrar routers
    app.include_router(transcribe.router)
    app.include_router(presupuesto.router)
    app.include_router(convert_image.router)
    logger.info("✓ Routers registrados correctamente")
    
except ImportError as e:
    logger.error("=" * 60)
    logger.error("✗ ERROR CRÍTICO: No se pudieron importar los routers")
    logger.error(f"Error: {e}")
    logger.error("=" * 60)
    logger.error("SOLUCIÓN: Instala las dependencias con: pip install -r requirements.txt")
    logger.error("Si usas venv, asegúrate de activarlo primero")
    logger.warning("⚠ Servidor iniciará SIN endpoints de API (/api/*)")
    logger.warning("⚠ Solo estarán disponibles los endpoints básicos (/, /health)")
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
            "presupuesto": "/api/presupuesto",
            "convert-image": "/api/convert-image"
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
    logger.info("  - POST /api/convert-image")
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

