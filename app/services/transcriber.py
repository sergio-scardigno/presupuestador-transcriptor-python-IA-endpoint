"""
Servicio de transcripción de audio usando Whisper.

Este módulo proporciona funcionalidades para:
- Cargar y cachear modelos de Whisper (carga lazy para no bloquear el inicio)
- Transcribir archivos de audio a texto
- Guardar archivos temporales de forma segura
"""

import os
import tempfile
from typing import Optional
import logging

# Importar whisper de forma lazy para evitar cargar el modelo al inicio
# Esto permite que la aplicación inicie sin esperar a que Whisper cargue
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError as e:
    WHISPER_AVAILABLE = False
    whisper = None
    logging.warning(f"Whisper no está disponible: {e}")

logger = logging.getLogger(__name__)

# ============================================================================
# CACHÉ DE MODELO WHISPER
# ============================================================================

# Variable global para cachear el modelo de Whisper
# Esto evita cargar el modelo múltiples veces, mejorando el rendimiento
_model_cache: Optional[object] = None


# ============================================================================
# FUNCIONES DE MODELO
# ============================================================================

def get_whisper_model(model_name: str = "base"):
    """
    Obtiene el modelo de Whisper, usando caché para evitar cargar múltiples veces.
    
    Los modelos disponibles son:
    - tiny: Más rápido, menos preciso
    - base: Balance entre velocidad y precisión (recomendado)
    - small: Más preciso, más lento
    - medium: Muy preciso, lento
    - large: Máxima precisión, muy lento
    
    Args:
        model_name: Nombre del modelo de Whisper a cargar
    
    Returns:
        Modelo de Whisper cargado
    
    Raises:
        ImportError: Si Whisper no está instalado
    
    Note:
        La primera llamada descargará el modelo si no está disponible localmente.
        Esto puede tardar varios minutos dependiendo del tamaño del modelo.
    """
    global _model_cache
    
    # Verificar que Whisper esté disponible
    if not WHISPER_AVAILABLE or whisper is None:
        raise ImportError(
            "Whisper no está instalado. "
            "Instala con: pip install git+https://github.com/openai/whisper.git"
        )
    
    # Si el modelo ya está cargado, reutilizarlo
    if _model_cache is None:
        logger.info(f"Cargando modelo Whisper: {model_name}")
        logger.info("Nota: La primera carga puede tardar varios minutos si el modelo no está descargado")
        
        # Cargar el modelo (descarga automáticamente si no existe)
        _model_cache = whisper.load_model(model_name)
        
        logger.info("Modelo Whisper cargado exitosamente")
    
    return _model_cache


# ============================================================================
# FUNCIONES DE TRANSCRIPCIÓN
# ============================================================================

def transcribe_audio(audio_file_path: str, model_name: str = "base") -> dict:
    """
    Transcribe un archivo de audio a texto usando Whisper.
    
    Esta función:
    1. Carga el modelo de Whisper (usando caché si está disponible)
    2. Transcribe el audio especificando español como idioma
    3. Extrae el texto y la duración del audio
    4. Retorna un diccionario con los resultados
    
    Args:
        audio_file_path: Ruta completa al archivo de audio a transcribir
        model_name: Nombre del modelo de Whisper a usar
                   (tiny, base, small, medium, large)
    
    Returns:
        dict: Diccionario con:
            - texto: Texto transcrito del audio
            - duracion_segundos: Duración del audio en segundos (opcional)
    
    Raises:
        ImportError: Si Whisper no está instalado
        Exception: Si hay un error durante la transcripción
    
    Example:
        >>> resultado = transcribe_audio("/tmp/audio.webm", "base")
        >>> print(resultado["texto"])
        "Necesito una página web con 5 páginas..."
    """
    # Verificar que Whisper esté disponible
    if not WHISPER_AVAILABLE:
        raise ImportError("Whisper no está disponible. Verifica la instalación.")
    
    try:
        # Obtener modelo de Whisper (usa caché si está disponible)
        model = get_whisper_model(model_name)
        
        logger.info(f"Transcribiendo audio: {audio_file_path}")
        logger.info(f"Usando modelo: {model_name}")
        
        # Transcribir el audio especificando español como idioma
        # language="es" mejora la precisión para español
        result = model.transcribe(audio_file_path, language="es")
        
        # Extraer texto transcrito (eliminar espacios al inicio/final)
        texto = result["text"].strip()
        
        # Extraer duración del audio desde los segmentos
        # Si hay segmentos, tomar el tiempo final del último segmento
        duracion = None
        if result.get("segments"):
            ultimo_segmento = result["segments"][-1]
            duracion = ultimo_segmento.get("end", 0)
        
        logger.info(f"Transcripción completada. Duración: {duracion}s, Texto: {texto[:100]}...")
        
        return {
            "texto": texto,
            "duracion_segundos": duracion
        }
        
    except Exception as e:
        logger.error(f"Error al transcribir audio: {str(e)}", exc_info=True)
        raise Exception(f"Error en la transcripción: {str(e)}")


# ============================================================================
# FUNCIONES DE MANEJO DE ARCHIVOS
# ============================================================================

def save_uploaded_file(uploaded_file, max_size_mb: int = 10) -> str:
    """
    Guarda un archivo subido en un archivo temporal del sistema.
    
    Esta función:
    1. Crea un archivo temporal con la extensión original
    2. Lee el contenido del archivo subido
    3. Valida el tamaño del archivo
    4. Escribe el contenido al archivo temporal
    5. Retorna la ruta del archivo temporal
    
    Args:
        uploaded_file: Archivo subido desde FastAPI (UploadFile)
        max_size_mb: Tamaño máximo permitido en MB (default: 10MB)
    
    Returns:
        str: Ruta completa al archivo temporal guardado
    
    Raises:
        ValueError: Si el archivo excede el tamaño máximo
        Exception: Si hay un error al guardar el archivo
    
    Note:
        El archivo temporal NO se elimina automáticamente.
        Es responsabilidad del llamador eliminar el archivo después de usarlo.
    """
    # Determinar extensión del archivo original
    # Si no hay nombre de archivo, usar .webm por defecto
    suffix = ".webm"
    if uploaded_file.filename:
        _, ext = os.path.splitext(uploaded_file.filename)
        suffix = ext if ext else ".webm"
    
    # Crear archivo temporal con la extensión correcta
    # delete=False para que no se elimine automáticamente
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    
    try:
        # Leer todo el contenido del archivo subido
        content = uploaded_file.file.read()
        
        # Verificar tamaño del archivo
        size_mb = len(content) / (1024 * 1024)  # Convertir bytes a MB
        
        if size_mb > max_size_mb:
            raise ValueError(f"El archivo es demasiado grande. Máximo: {max_size_mb}MB, recibido: {size_mb:.2f}MB")
        
        # Escribir contenido al archivo temporal
        temp_file.write(content)
        temp_file.close()  # Cerrar el archivo para asegurar que se escriba
        
        logger.info(f"Archivo guardado temporalmente: {temp_file.name} ({size_mb:.2f}MB)")
        
        return temp_file.name
        
    except Exception as e:
        # Si hay un error, limpiar el archivo temporal creado
        if os.path.exists(temp_file.name):
            try:
                os.unlink(temp_file.name)
                logger.debug(f"Archivo temporal eliminado después de error: {temp_file.name}")
            except:
                pass  # Ignorar errores al eliminar
        
        # Re-lanzar la excepción para que el llamador la maneje
        raise
