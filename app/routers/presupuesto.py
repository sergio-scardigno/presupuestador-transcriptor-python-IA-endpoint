from fastapi import APIRouter, HTTPException, Depends, Security
import logging
from app.models.schemas import PresupuestoRequest, PresupuestoResponse
from app.services.gemini_service import generate_presupuesto
from app.auth import validate_api_token, api_key_header

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["presupuesto"])


@router.post("/presupuesto", response_model=PresupuestoResponse)
async def presupuesto_endpoint(
    request: PresupuestoRequest,
    api_key: str = Security(api_key_header)
):
    """
    Endpoint para generar un presupuesto web a partir de texto transcrito.
    
    Analiza el texto usando Google Gemini y genera un presupuesto estructurado
    con características detectadas, desglose de precios y descripción textual.
    Requiere el header x-api-key con un token válido.
    """
    # Validar el token
    validate_api_token(api_key)
    try:
        texto = request.texto.strip()
        
        # Validar que el texto no esté vacío
        if not texto or len(texto) < 10:
            raise HTTPException(
                status_code=400,
                detail="El texto es demasiado corto. Mínimo 10 caracteres."
            )
        
        logger.info(f"Generando presupuesto para texto de {len(texto)} caracteres")
        
        # Generar presupuesto
        resultado = generate_presupuesto(texto)
        
        # Validar estructura de respuesta
        if not resultado.get("presupuesto") or not resultado.get("caracteristicas_detectadas"):
            raise HTTPException(
                status_code=500,
                detail="Error al generar presupuesto: estructura de respuesta inválida"
            )
        
        logger.info(f"Presupuesto generado exitosamente: ${resultado['presupuesto']['precio_total']}")
        
        return PresupuestoResponse(**resultado)
        
    except ValueError as e:
        logger.error(f"Error de validación: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except ConnectionError as e:
        logger.error(f"Error de conexión: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="No se pudo conectar con el servicio de análisis. Por favor, verifica que GEMINI_API_KEY esté configurada correctamente."
        )
    except Exception as e:
        logger.error(f"Error al generar presupuesto: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error al generar presupuesto: {str(e)}"
        )

