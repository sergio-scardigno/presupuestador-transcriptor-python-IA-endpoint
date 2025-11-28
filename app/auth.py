from fastapi import HTTPException, Header, Security
from fastapi.security import APIKeyHeader
import logging
import os

logger = logging.getLogger(__name__)

API_ACCESS_TOKEN = os.getenv("API_ACCESS_TOKEN")

# Definir el esquema de seguridad para OpenAPI
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)


def validate_api_token(api_key: str):
    """
    Valida que el header x-api-key coincida con la clave configurada.
    """
    if not API_ACCESS_TOKEN:
        logger.error("API_ACCESS_TOKEN no está configurada en el backend.")
        raise HTTPException(
            status_code=503,
            detail="El servicio no está correctamente configurado. Falta API_ACCESS_TOKEN."
        )

    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="Header x-api-key requerido."
        )

    if api_key != API_ACCESS_TOKEN:
        raise HTTPException(
            status_code=403,
            detail="Token de acceso inválido."
        )

    return True

