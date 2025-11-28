"""
Servicio de análisis de texto y generación de presupuestos usando Google Gemini.

Este módulo proporciona funcionalidades para:
- Configurar conexión con Google Generative AI (Gemini)
- Generar prompts estructurados para análisis de proyectos web
- Analizar texto usando modelos de IA (Gemini)
- Generar presupuestos estructurados con precios y características
"""

import json
import os
import logging
from typing import Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN DE GEMINI
# ============================================================================

# API Key y modelo de Gemini
# La configuración se hace de forma lazy para no bloquear la importación
GEMINI_API_KEY = None
GEMINI_MODEL = None
GEMINI_CLIENT = None


def _init_gemini_config():
    """Inicializa la configuración de Gemini de forma lazy."""
    global GEMINI_API_KEY, GEMINI_MODEL, GEMINI_CLIENT
    
    if GEMINI_CLIENT is not None:
        return  # Ya está inicializado
    
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY no está configurada. "
            "Por favor, configura la variable de entorno GEMINI_API_KEY con tu API key de Google."
        )
    
    # Configurar la API de Gemini
    genai.configure(api_key=GEMINI_API_KEY)
    
    # Inicializar el cliente del modelo
    GEMINI_CLIENT = genai.GenerativeModel(GEMINI_MODEL)
    
    logger.info(f"API de Gemini configurada con modelo: {GEMINI_MODEL}")


# Inicializar configuración al importar (pero de forma segura)
try:
    _init_gemini_config()
except Exception as e:
    logger.warning(f"No se pudo inicializar configuración de Gemini: {e}")


# ============================================================================
# FUNCIONES DE PROMPT
# ============================================================================

def get_preset_prompt() -> str:
    """
    Retorna el template del prompt para análisis de proyectos web.
    """
    return """Eres un experto en presupuestación de proyectos web con conocimiento del mercado latinoamericano. Analiza el siguiente texto y genera un presupuesto realista y detallado.

⚠️ CRÍTICO: DEBES USAR NÚMEROS ESPECÍFICOS, NO RANGOS. Por ejemplo, usa 1500 NO "$500 - $2,000"

GUÍAS DE PRECIOS (en USD - elige un número específico dentro de cada rango):
- Landing page simple (1-3 páginas): $300 
- Landing page con diseño premium: $600
- Sitio corporativo (5-10 páginas): $1000 
- E-commerce básico (hasta 50 productos): $1500
- E-commerce completo (100+ productos): $2000
- Blog personal: $1000
- Blog corporativo: $1500

TIPOS DE WEB REFERENCIA (puedes modificar manualmente estos precios antes de enviar el prompt):
- landing_page_basica: 300 USD — 1 a 3 secciones, copy sencillo y formulario
- landing_page_premium: 600 USD — una página extensa con animaciones y diseño exclusivo
- sitio_corporativo: 1000 USD — 6 a 10 páginas, secciones institucionales y blog básico
- ecommerce_basico: 6200 USD — hasta 50 productos, carrito y pasarela estándar
- ecommerce_completo: 1500 USD — 100+ productos, múltiples medios de pago e integraciones
- portal_contenidos: 2000 USD — blog/noticias con categorías, búsqueda y comentarios
- plataforma_membresias: 2000 USD — gestión de usuarios, pagos recurrentes y panel privado
- web_personal_branding: 2400 USD — marca personal con storytelling y portfolio

PRECIOS POR FUNCIONALIDAD (elige un número específico dentro del rango):
- Carrito de compras básico: $500)
- Sistema de pagos (MercadoPago/PayPal): $300
- Panel de administración básico: $1000 
- Panel de administración avanzado: $1500
- Sistema de usuarios/autenticación: $1000
- Blog/CMS: $1000
- Formularios de contacto: $100
- Chat en vivo: $300
- Integración con APIs externas: $300

COMPLEJIDAD DE DISEÑO:
- Básico (plantilla adaptada): +0% al precio base
- Medio (diseño personalizado): +30% al precio base
- Avanzado (diseño único con animaciones): +50% al precio base
- Premium (diseño exclusivo, alta calidad): +80% al precio base

REGLAS CRÍTICAS:
1. precio_total DEBE ser un NÚMERO (ejemplo: 8500), NO un rango, NO una lista, NO una expresión
2. Cada precio en desglose DEBE ser un NÚMERO (ejemplo: 2000), NO un string como "$500 - $2,000"
3. paginas DEBE ser un NÚMERO ENTERO (ejemplo: 5), NO una lista
4. El precio_total debe ser la SUMA EXACTA de todos los precios del desglose
5. NO uses símbolos de dólar ($) en los números, solo números
6. NO uses comas en los números, usa punto para decimales si es necesario
7. Debes elegir el tipo de web más cercano de la tabla anterior y reportarlo en `caracteristicas_detectadas.tipo_sitio`
8. Debes incluir `caracteristicas_detectadas.precio_tipo_sitio` con el precio base en USD como NÚMERO (ejemplo: 3200)

FORMATO DE RESPUESTA (responde ÚNICAMENTE con JSON válido):

{{
  "precio_total": 8500,
  "moneda": "USD",
  "desglose": [
    {{
      "item": "Desarrollo Frontend",
      "precio": 3000,
      "descripcion": "Desarrollo de interfaz de usuario responsive con diseño personalizado"
    }},
    {{
      "item": "Integración de pagos",
      "precio": 800,
      "descripcion": "Integración con MercadoPago para procesamiento de pagos"
    }}
  ],
  "texto_descriptivo": "Presupuesto detallado del proyecto basado en las características mencionadas...",
  "caracteristicas_detectadas": {{
    "paginas": 5,
    "funcionalidades": ["e-commerce", "blog"],
    "integraciones": ["MercadoPago"],
    "tipo_sitio": "landing_page_premium",
    "precio_tipo_sitio": 3200,
    "complejidad_diseno": "medio"
  }}
}}

TEXTO A ANALIZAR:
{{texto}}

IMPORTANTE: 
- Responde SOLO con el JSON válido, sin markdown, sin código, sin explicaciones
- Todos los precios deben ser NÚMEROS, no strings con rangos
- precio_total y paginas deben ser NÚMEROS, no listas ni arrays"""

# ============================================================================
# FUNCIONES DE NORMALIZACIÓN
# ============================================================================

def _normalize_presupuesto_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normaliza los datos del presupuesto para asegurar que los tipos sean correctos.
    Convierte strings de rangos a números, listas a números, etc.
    
    Args:
        data: Diccionario con los datos del presupuesto sin normalizar
    
    Returns:
        Dict[str, Any]: Diccionario con los datos normalizados
    """
    import re
    
    # Normalizar precio_total
    if isinstance(data.get("precio_total"), list):
        # Si es una lista, sumar todos los valores numéricos
        precio_total = sum(float(x) for x in data["precio_total"] if isinstance(x, (int, float)))
        data["precio_total"] = precio_total
        logger.warning(f"precio_total era una lista, normalizado a: {precio_total}")
    elif isinstance(data.get("precio_total"), str):
        # Si es un string, intentar extraer el primer número
        numbers = re.findall(r'\d+\.?\d*', data["precio_total"].replace(',', ''))
        if numbers:
            data["precio_total"] = float(numbers[0])
            logger.warning(f"precio_total era un string, normalizado a: {data['precio_total']}")
    
    # Normalizar desglose
    if "desglose" in data and isinstance(data["desglose"], list):
        for item in data["desglose"]:
            if isinstance(item, dict):
                # Normalizar precio del item
                precio = item.get("precio")
                if isinstance(precio, str):
                    # Extraer número del string (ej: "$500 - $2,000" -> 500)
                    numbers = re.findall(r'\d+\.?\d*', precio.replace(',', ''))
                    if numbers:
                        item["precio"] = float(numbers[0])  # Usar el primer número
                        logger.debug(f"Precio normalizado de string '{precio}' a {item['precio']}")
                elif isinstance(precio, list):
                    # Si es lista, usar el primer valor numérico
                    precio_num = next((float(x) for x in precio if isinstance(x, (int, float))), 0.0)
                    item["precio"] = precio_num
                    logger.warning(f"Precio era una lista, normalizado a: {precio_num}")
                
                # Asegurar que descripcion existe
                if "descripcion" not in item:
                    item["descripcion"] = item.get("item", "Sin descripción")
                    logger.warning(f"Falta descripción en item '{item.get('item')}', agregada descripción por defecto")
    
    # Normalizar caracteristicas_detectadas
    if "caracteristicas_detectadas" in data:
        carac = data["caracteristicas_detectadas"]
        if isinstance(carac, dict):
            # Normalizar paginas
            if isinstance(carac.get("paginas"), list):
                # Si es lista, usar el primer valor o el promedio
                paginas_list = [x for x in carac["paginas"] if isinstance(x, (int, float))]
                if paginas_list:
                    carac["paginas"] = int(sum(paginas_list) / len(paginas_list))
                    logger.warning(f"paginas era una lista, normalizado a: {carac['paginas']}")
            elif isinstance(carac.get("paginas"), str):
                numbers = re.findall(r'\d+', carac["paginas"])
                if numbers:
                    carac["paginas"] = int(numbers[0])
                    logger.warning(f"paginas era un string, normalizado a: {carac['paginas']}")
            
            # Normalizar precio de tipo de sitio
            precio_tipo = carac.get("precio_tipo_sitio")
            if isinstance(precio_tipo, list):
                precio_list = [x for x in precio_tipo if isinstance(x, (int, float))]
                if precio_list:
                    carac["precio_tipo_sitio"] = float(precio_list[0])
                    logger.warning(
                        f"precio_tipo_sitio era una lista, normalizado a: {carac['precio_tipo_sitio']}"
                    )
            elif isinstance(precio_tipo, str):
                numbers = re.findall(r'\d+\.?\d*', precio_tipo.replace(',', ''))
                if numbers:
                    carac["precio_tipo_sitio"] = float(numbers[0])
                    logger.warning(
                        f"precio_tipo_sitio era un string, normalizado a: {carac['precio_tipo_sitio']}"
                    )
    
    return data


# ============================================================================
# FUNCIONES DE ANÁLISIS CON GEMINI
# ============================================================================

def analyze_text_with_gemini(texto: str) -> Dict[str, Any]:
    """
    Analiza un texto usando Gemini y genera un presupuesto estructurado.
    
    Esta función:
    1. Prepara el prompt con el texto a analizar
    2. Envía la solicitud a Gemini usando la API de Google Generative AI
    3. Extrae y parsea el JSON de la respuesta
    4. Valida y normaliza la estructura del presupuesto
    5. Retorna el presupuesto estructurado
    
    Args:
        texto: Texto transcrito del audio que describe el proyecto web
    
    Returns:
        Dict[str, Any]: Diccionario con el presupuesto estructurado:
            - precio_total: Precio total del proyecto
            - moneda: Moneda del presupuesto
            - desglose: Lista de items con precios
            - texto_descriptivo: Descripción textual
            - caracteristicas_detectadas: Características extraídas
    
    Raises:
        ValueError: Si el JSON no es válido o falta información requerida
        ConnectionError: Si no se puede conectar con Gemini
        Exception: Si hay un error general en el procesamiento
    
    Note:
        El tiempo de respuesta depende del modelo de Gemini usado.
        Modelos más grandes (gemini-1.5-pro) tardan más pero son más precisos.
    """
    # Asegurar que la configuración esté inicializada
    try:
        _init_gemini_config()
    except ValueError as e:
        # Si falla la inicialización por falta de API key, lanzar ConnectionError
        logger.error(f"Error de configuración: {str(e)}")
        raise ConnectionError(str(e))
    
    try:
        # ====================================================================
        # PREPARACIÓN DEL PROMPT
        # ====================================================================
        
        # Obtener el template del prompt y reemplazar el placeholder con el texto
        prompt = get_preset_prompt().format(texto=texto)
        
        logger.info(f"Enviando solicitud a Gemini (modelo: {GEMINI_MODEL})")
        logger.debug(f"Texto a analizar (primeros 200 chars): {texto[:200]}...")
        
        # ====================================================================
        # LLAMADA A LA API DE GEMINI
        # ====================================================================
        
        if GEMINI_CLIENT is None:
            raise ValueError("Configuración de Gemini no inicializada")
        
        # Configurar generación con parámetros específicos
        generation_config = {
            "temperature": 0.3,  # Baja temperatura para respuestas más deterministas
            "top_p": 0.9,  # Control de diversidad
            "top_k": 40,  # Top-k sampling
            "max_output_tokens": 2048,  # Máximo de tokens en la respuesta
        }
        
        # Realizar petición a Gemini
        try:
            response = GEMINI_CLIENT.generate_content(
                prompt,
                generation_config=generation_config
            )
        except Exception as e:
            logger.error(f"Error al comunicarse con Gemini: {e}")
            raise ConnectionError(f"Error al comunicarse con Gemini: {e}")
        
        # Verificar que la respuesta sea exitosa
        if not response or not response.text:
            error_msg = "Error: Gemini no devolvió una respuesta válida"
            logger.error(error_msg)
            raise ConnectionError(error_msg)
        
        # ====================================================================
        # PROCESAMIENTO DE LA RESPUESTA
        # ====================================================================
        
        # Extraer el contenido de la respuesta
        respuesta_texto = response.text.strip()
        
        logger.info("Respuesta recibida de Gemini")
        logger.info(f"Respuesta completa (primeros 1000 chars): {respuesta_texto[:1000]}")
        logger.debug(f"Respuesta completa: {respuesta_texto}")
        
        # ====================================================================
        # EXTRACCIÓN Y PARSEO DEL JSON
        # ====================================================================
        
        # Gemini a veces agrega texto adicional antes/después del JSON
        # Buscar el primer objeto JSON válido completo usando contador de llaves
        json_start = respuesta_texto.find("{")
        
        if json_start == -1:
            logger.error(f"No se encontró JSON en la respuesta. Respuesta completa: {respuesta_texto}")
            raise ValueError("No se encontró JSON válido en la respuesta de Gemini")
        
        # Encontrar el cierre del primer objeto JSON usando contador de llaves
        # Esto asegura que solo extraigamos el primer objeto completo, no texto adicional
        brace_count = 0
        json_end = json_start
        
        for i in range(json_start, len(respuesta_texto)):
            char = respuesta_texto[i]
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    json_end = i + 1
                    break
        
        if brace_count != 0:
            # No se encontró un objeto JSON completo, intentar con el último }
            logger.warning("No se encontró cierre completo del JSON, usando último }")
            json_end = respuesta_texto.rfind("}") + 1
            if json_end == 0:
                raise ValueError("No se encontró JSON válido completo en la respuesta de Gemini")
        
        # Extraer solo la parte JSON de la respuesta
        json_texto = respuesta_texto[json_start:json_end]
        
        logger.debug(f"JSON extraído (primeros 500 chars): {json_texto[:500]}")
        logger.debug(f"JSON extraído (últimos 200 chars): {json_texto[-200:]}")
        
        # Intentar parsear el JSON
        try:
            presupuesto_data = json.loads(json_texto)
            # Normalizar los datos para asegurar tipos correctos
            presupuesto_data = _normalize_presupuesto_data(presupuesto_data)
            logger.info("JSON parseado y normalizado exitosamente")
        except json.JSONDecodeError as json_err:
            logger.error(f"Error al parsear JSON: {str(json_err)}")
            logger.error(f"Posición del error: línea {json_err.lineno}, columna {json_err.colno}")
            logger.error(f"JSON completo recibido (primeros 1000 chars): {json_texto[:1000]}")
            logger.error(f"JSON completo recibido (últimos 500 chars): {json_texto[-500:]}")
            
            # Intentar limpiar el JSON (remover saltos de línea problemáticos)
            try:
                json_cleaned = json_texto.replace('\n', ' ').replace('\r', ' ')
                presupuesto_data = json.loads(json_cleaned)
                # Normalizar los datos después de limpiar
                presupuesto_data = _normalize_presupuesto_data(presupuesto_data)
                logger.warning("JSON parseado exitosamente después de limpieza básica y normalizado")
            except Exception as clean_err:
                # Si aún falla, intentar extraer solo hasta donde falla
                logger.warning(f"Limpieza básica falló: {clean_err}, intentando extracción más agresiva")
                try:
                    # Intentar parsear solo hasta el error reportado
                    if hasattr(json_err, 'pos'):
                        json_truncated = json_texto[:json_err.pos]
                        # Buscar el último } válido antes del error
                        last_brace = json_truncated.rfind('}')
                        if last_brace > 0:
                            json_truncated = json_truncated[:last_brace + 1]
                            presupuesto_data = json.loads(json_truncated)
                            presupuesto_data = _normalize_presupuesto_data(presupuesto_data)
                            logger.warning("JSON parseado exitosamente después de truncar en el error")
                        else:
                            raise
                    else:
                        raise
                except:
                    # Si aún falla, lanzar error con información detallada
                    raise ValueError(
                        f"Error al parsear JSON de Gemini: {str(json_err)}. "
                        f"JSON recibido (primeros 500 chars): {json_texto[:500]}"
                    )
        
        # ====================================================================
        # VALIDACIÓN Y NORMALIZACIÓN
        # ====================================================================
        
        # Verificar que el JSON tenga el campo requerido
        if "precio_total" not in presupuesto_data:
            raise ValueError("El JSON no contiene 'precio_total'")
        
        # Normalizar estructura: agregar campos faltantes con valores por defecto
        if "desglose" not in presupuesto_data:
            presupuesto_data["desglose"] = []
            
        if "caracteristicas_detectadas" not in presupuesto_data:
            presupuesto_data["caracteristicas_detectadas"] = {
                "paginas": 0,
                "funcionalidades": [],
                "integraciones": [],
                "tipo_sitio": None,
                "precio_tipo_sitio": None,
                "complejidad_diseno": None
            }
            
        if "texto_descriptivo" not in presupuesto_data:
            presupuesto_data["texto_descriptivo"] = ""
            
        if "moneda" not in presupuesto_data:
            presupuesto_data["moneda"] = "USD"
        
        logger.info(
            f"Presupuesto generado: ${presupuesto_data.get('precio_total', 0)} "
            f"{presupuesto_data.get('moneda', 'USD')}"
        )
        
        return presupuesto_data
        
    except json.JSONDecodeError as e:
        # Error específico de parsing JSON
        logger.error(f"Error al parsear JSON de Gemini: {str(e)}")
        if 'respuesta_texto' in locals():
            logger.error(f"Respuesta recibida: {respuesta_texto[:500]}")
        raise ValueError(f"Error al procesar respuesta de Gemini: JSON inválido. {str(e)}")
        
    except ValueError as e:
        # Error de configuración (API key faltante, etc.)
        logger.error(f"Error de configuración de Gemini: {str(e)}")
        raise ConnectionError(
            f"Error de configuración: {str(e)}. "
            f"Verifica que GEMINI_API_KEY esté configurada correctamente."
        )
    except ConnectionError as e:
        # Error de conexión con Gemini
        logger.error(f"Error de conexión con Gemini: {str(e)}")
        raise ConnectionError(
            f"No se pudo conectar con Gemini. "
            f"Verifica que GEMINI_API_KEY esté configurada correctamente y que tengas conexión a internet."
        )
        
    except Exception as e:
        # Error general
        logger.error(f"Error al comunicarse con Gemini: {str(e)}", exc_info=True)
        raise Exception(f"Error al generar presupuesto: {str(e)}")


# ============================================================================
# FUNCIÓN PRINCIPAL DE GENERACIÓN DE PRESUPUESTO
# ============================================================================

def generate_presupuesto(texto: str) -> Dict[str, Any]:
    """
    Función principal que genera un presupuesto completo a partir de texto.
    
    Esta función orquesta todo el proceso:
    1. Valida el texto de entrada
    2. Llama a Gemini para analizar el texto
    3. Estructura la respuesta completa con todos los campos requeridos
    4. Retorna el presupuesto listo para enviar al cliente
    
    Args:
        texto: Texto transcrito del audio que describe el proyecto web
               Debe tener al menos 10 caracteres
    
    Returns:
        Dict[str, Any]: Diccionario con la estructura completa del presupuesto:
            - texto_transcrito: Texto original
            - presupuesto: Objeto con precio_total, moneda y desglose
            - texto_descriptivo: Descripción textual del presupuesto
            - caracteristicas_detectadas: Características extraídas
    
    Raises:
        ValueError: Si el texto es demasiado corto o hay errores de validación
        Exception: Si hay errores en el procesamiento
    
    Example:
        >>> texto = "Necesito una página web con 5 páginas, integración con MercadoPago"
        >>> resultado = generate_presupuesto(texto)
        >>> print(resultado["presupuesto"]["precio_total"])
        15000.0
    """
    # Validar que el texto tenga suficiente contenido
    if not texto or len(texto.strip()) < 10:
        raise ValueError("El texto es demasiado corto para analizar. Mínimo 10 caracteres.")
    
    # Analizar el texto con Gemini
    presupuesto_data = analyze_text_with_gemini(texto)
    
    # Estructurar respuesta completa con todos los campos requeridos
    resultado = {
        "texto_transcrito": texto,
        "presupuesto": {
            "precio_total": presupuesto_data.get("precio_total", 0),
            "moneda": presupuesto_data.get("moneda", "USD"),
            "desglose": presupuesto_data.get("desglose", [])
        },
        "texto_descriptivo": presupuesto_data.get("texto_descriptivo", ""),
        "caracteristicas_detectadas": presupuesto_data.get("caracteristicas_detectadas", {
            "paginas": 0,
            "funcionalidades": [],
            "integraciones": [],
            "tipo_sitio": None,
            "precio_tipo_sitio": None,
            "complejidad_diseno": None
        })
    }
    
    return resultado

