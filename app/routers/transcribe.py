from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Security
from fastapi.responses import JSONResponse
import os
import logging
from dotenv import load_dotenv
from app.models.schemas import TranscribeResponse
from app.services.transcriber import transcribe_audio, save_uploaded_file
from app.auth import validate_api_token, api_key_header

load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["transcribe"])

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
MAX_FILE_SIZE_MB = 10


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_endpoint(
    audio: UploadFile = File(...),
    api_key: str = Security(api_key_header)
):
    """
    Endpoint para transcribir audio a texto usando Whisper.
    
    Acepta archivos de audio (WAV, MP3, WebM, etc.) y devuelve el texto transcrito.
    Requiere el header x-api-key con un token válido.
    """
    # Validar el token
    validate_api_token(api_key)
    temp_file_path = None
    
    try:
        # Validar tipo de archivo
        if not audio.content_type or not audio.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="El archivo debe ser de tipo audio"
            )
        
        logger.info(f"Recibiendo archivo de audio: {audio.filename} ({audio.content_type})")
        
        # Guardar archivo temporalmente
        temp_file_path = save_uploaded_file(audio, max_size_mb=MAX_FILE_SIZE_MB)
        
        # Transcribir
        resultado = transcribe_audio(temp_file_path, model_name=WHISPER_MODEL)
        
        # Limpiar archivo temporal
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        return TranscribeResponse(
            texto=resultado["texto"],
            duracion_segundos=resultado.get("duracion_segundos")
        )
        
    except ValueError as e:
        logger.error(f"Error de validación: {str(e)}")
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error al transcribir: {str(e)}")
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar el audio: {str(e)}"
        )

