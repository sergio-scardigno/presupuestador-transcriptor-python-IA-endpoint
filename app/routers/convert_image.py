from fastapi import APIRouter, HTTPException, Security, UploadFile, File
from fastapi.responses import Response
import logging
from io import BytesIO
from PIL import Image
from app.auth import validate_api_token, api_key_header

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["convert-image"])


@router.post("/convert-image")
async def convert_image_to_webp(
    file: UploadFile = File(...),
    api_key: str = Security(api_key_header),
    quality: int = 85
):
    """
    Convierte una imagen a formato WebP.
    
    Acepta formatos comunes de imagen (JPEG, PNG, GIF, BMP, TIFF, etc.)
    y devuelve la imagen convertida en formato WebP.
    
    Args:
        file: Archivo de imagen a convertir
        api_key: Token de autenticación (header x-api-key)
        quality: Calidad de compresión WebP (1-100, por defecto 85)
    
    Returns:
        Response: Imagen en formato WebP con content-type image/webp
    """
    # Validar el token
    validate_api_token(api_key)
    
    # Validar calidad
    if quality < 1 or quality > 100:
        raise HTTPException(
            status_code=400,
            detail="La calidad debe estar entre 1 y 100"
        )
    
    try:
        # Leer el contenido del archivo
        contents = await file.read()
        
        if not contents:
            raise HTTPException(
                status_code=400,
                detail="El archivo está vacío"
            )
        
        # Validar tamaño máximo (10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(contents) > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"El archivo es demasiado grande. Tamaño máximo: 10MB"
            )
        
        logger.info(f"Convirtiendo imagen: {file.filename} ({len(contents)} bytes)")
        
        # Abrir la imagen con Pillow
        try:
            image = Image.open(BytesIO(contents))
        except Exception as e:
            logger.error(f"Error al abrir la imagen: {str(e)}")
            raise HTTPException(
                status_code=400,
                detail=f"No se pudo procesar la imagen. Formato no soportado o archivo corrupto: {str(e)}"
            )
        
        # Convertir a RGB si es necesario (WebP no soporta todos los modos)
        if image.mode in ('RGBA', 'LA', 'P'):
            # Si tiene transparencia, mantenerla
            if image.mode == 'P' and 'transparency' in image.info:
                image = image.convert('RGBA')
            elif image.mode == 'LA':
                image = image.convert('RGBA')
            # Si ya es RGBA, mantenerlo
        elif image.mode not in ('RGB', 'RGBA'):
            # Convertir otros modos a RGB
            image = image.convert('RGB')
        
        # Convertir a WebP
        output = BytesIO()
        try:
            # Guardar como WebP
            image.save(
                output,
                format='WEBP',
                quality=quality,
                method=6  # Método de compresión (0-6, 6 es el más lento pero mejor compresión)
            )
            output.seek(0)
            
            webp_data = output.getvalue()
            logger.info(f"Imagen convertida exitosamente: {len(webp_data)} bytes (reducción: {len(contents) - len(webp_data)} bytes)")
            
            # Devolver la imagen WebP
            return Response(
                content=webp_data,
                media_type="image/webp",
                headers={
                    "Content-Disposition": f"attachment; filename={file.filename.rsplit('.', 1)[0]}.webp"
                }
            )
            
        except Exception as e:
            logger.error(f"Error al convertir a WebP: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Error al convertir la imagen a WebP: {str(e)}"
            )
    
    except HTTPException:
        # Re-lanzar HTTPException sin modificar
        raise
    except Exception as e:
        logger.error(f"Error inesperado al procesar imagen: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la imagen: {str(e)}"
        )

