# Sistema de Presupuesto Web por Audio

Sistema completo que permite grabar audio, transcribirlo con Whisper y generar presupuestos web automatizados usando Google Gemini (IA).

## 🚀 Características

- **Transcripción de Audio**: Convierte archivos de audio a texto usando Whisper (OpenAI)
- **Generación de Presupuestos**: Analiza texto y genera presupuestos estructurados usando Google Gemini (IA)
- **API REST**: Endpoints documentados con Swagger/OpenAPI
- **Validación de Datos**: Schemas Pydantic para validación automática

## 📋 Requisitos

- Python 3.8+
- API Key de Google Gemini (obtener en [Google AI Studio](https://makersuite.google.com/app/apikey))
- Espacio en disco para modelos de Whisper (varía según modelo)

## 🛠️ Instalación

### 1. Crear y activar entorno virtual (recomendado)

```bash
# Crear venv
python -m venv venv

# Activar venv (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activar venv (Windows CMD)
venv\Scripts\activate.bat

# Activar venv (Linux/Mac)
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

**Nota**: La instalación de Whisper puede tardar varios minutos ya que descarga el modelo.

### 3. Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```env
# Configuración de Google Gemini
GEMINI_API_KEY=tu_api_key_de_google_aqui
GEMINI_MODEL=gemini-1.5-flash

# Configuración de Whisper
WHISPER_MODEL=base

# Configuración de CORS (separar múltiples URLs con comas)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

**Nota**: Para obtener tu API key de Gemini:
1. Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Crea una nueva API key
3. Cópiala y pégala en `GEMINI_API_KEY`

### 4. Iniciar el servidor

```bash
uvicorn app.main:app --reload --port 8000
```

El servidor estará disponible en: `http://localhost:8000`

## 📚 Documentación de la API

### Swagger UI (Interactivo)

Accede a la documentación interactiva en:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Desde Swagger UI puedes:
- Ver todos los endpoints disponibles
- Probar los endpoints directamente desde el navegador
- Ver ejemplos de request/response
- Validar datos antes de enviar

### Endpoints Disponibles

#### 1. Transcripción de Audio
- **Endpoint**: `POST /api/transcribe`
- **Descripción**: Transcribe archivo de audio a texto
- **Formato**: `multipart/form-data`
- **Parámetros**:
  - `audio`: Archivo de audio (WAV, MP3, WebM, etc.)
- **Respuesta**:
  ```json
  {
    "texto": "Texto transcrito...",
    "duracion_segundos": 45.5
  }
  ```

#### 2. Generación de Presupuesto
- **Endpoint**: `POST /api/presupuesto`
- **Descripción**: Genera presupuesto estructurado a partir de texto
- **Formato**: `application/json`
- **Body**:
  ```json
  {
    "texto": "Necesito una página web con 5 páginas, integración con MercadoPago..."
  }
  ```
- **Respuesta**:
  ```json
  {
    "texto_transcrito": "...",
    "presupuesto": {
      "precio_total": 15000.0,
      "moneda": "USD",
      "desglose": [...]
    },
    "texto_descriptivo": "...",
    "caracteristicas_detectadas": {...}
  }
  ```

#### 3. Health Check
- **Endpoint**: `GET /health`
- **Descripción**: Verifica el estado del servidor

#### 4. Información de la API
- **Endpoint**: `GET /`
- **Descripción**: Información básica de la API

## 🧪 Pruebas

### Usando Swagger UI

1. Abre http://localhost:8000/docs en tu navegador
2. Expande el endpoint que quieres probar
3. Haz clic en "Try it out"
4. Completa los parámetros
5. Haz clic en "Execute"
6. Revisa la respuesta

### Usando cURL

```bash
# Probar endpoint de presupuesto
curl -X POST "http://localhost:8000/api/presupuesto" \
  -H "Content-Type: application/json" \
  -d '{"texto": "Necesito una página web con 5 páginas, integración con MercadoPago y diseño moderno"}'
```

### Usando Python

```python
import requests

# Probar endpoint de presupuesto
response = requests.post(
    "http://localhost:8000/api/presupuesto",
    json={"texto": "Necesito una página web con 5 páginas..."}
)
print(response.json())
```

## 📁 Estructura del Proyecto

```
presupuestador/
├── app/
│   ├── __init__.py
│   ├── main.py              # Aplicación FastAPI principal
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py      # Schemas Pydantic para validación
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── transcribe.py    # Router de transcripción
│   │   └── presupuesto.py   # Router de presupuesto
│   └── services/
│       ├── __init__.py
│       ├── transcriber.py   # Servicio de Whisper
│       └── gemini_service.py # Servicio de Google Gemini
├── requirements.txt
├── README.md
└── .env                     # Variables de entorno (crear manualmente)
```

## ⚙️ Configuración Avanzada

### Modelos de Whisper

Los modelos disponibles (de más rápido a más preciso):
- `tiny`: Más rápido, menos preciso
- `base`: Balance velocidad/precisión (recomendado)
- `small`: Más preciso, más lento
- `medium`: Muy preciso, lento
- `large`: Máxima precisión, muy lento

Configurar en `.env`:
```env
WHISPER_MODEL=base
```

### Modelos de Gemini

Modelos recomendados:
- `gemini-1.5-flash`: Rápido, bueno para la mayoría de casos (recomendado)
- `gemini-1.5-pro`: Más preciso, más lento, mejor para casos complejos
- `gemini-pro`: Modelo estándar

Configurar en `.env`:
```env
GEMINI_MODEL=gemini-1.5-flash
```

## 🐛 Solución de Problemas

### Error: "No se pudo conectar con Gemini" o "GEMINI_API_KEY no está configurada"
- Verifica que `GEMINI_API_KEY` esté configurada en el archivo `.env`
- Asegúrate de que la API key sea válida y no haya expirado
- Verifica que tengas cuota disponible en tu cuenta de Google Cloud
- Obtén una nueva API key en [Google AI Studio](https://makersuite.google.com/app/apikey)

### Error: "Whisper no puede transcribir"
- Verifica que el formato de audio sea compatible
- Verifica que el archivo no esté corrupto
- Revisa los logs del servidor para más detalles

### Error: "Timeout al generar presupuesto"
- Gemini puede tardar con modelos grandes o prompts complejos
- Considera usar `gemini-1.5-flash` para respuestas más rápidas
- Verifica tu conexión a internet

## 📝 Notas

- La primera transcripción puede tardar más (Whisper descarga el modelo)
- Los presupuestos generados son estimaciones basadas en IA
- El tiempo de respuesta depende del modelo de Gemini usado
- Gemini tiene límites de cuota según tu plan de Google Cloud

## 📄 Licencia

MIT




docker run -d --name presupuestador-test -p 8000:8000 -e GEMINI_API_KEY=tu_api_key_aqui -e GEMINI_MODEL=gemini-1.5-flash -e WHISPER_MODEL=base -e CORS_ORIGINS=http://localhost:3000 sergioscardigno82/presupuestador-api:latest

docker run -d --name presupuestador-test -p 8000:8000 `
  -e GEMINI_API_KEY=tu_api_key_aqui `
  -e GEMINI_MODEL=gemini-1.5-flash `
  -e WHISPER_MODEL=base `
  -e CORS_ORIGINS=http://localhost:3000 `
  sergioscardigno82/presupuestador-api:latest

docker build --no-cache -t sergioscardigno82/presupuestador-api:latest .
docker push sergioscardigno82/presupuestador-api:latest

