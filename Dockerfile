# ============================================================================
# Dockerfile para Presupuestador por Audio API
# ============================================================================
# Multi-stage build para optimizar el tamaño de la imagen final
# ============================================================================

# ----------------------------------------------------------------------------
# Stage 1: Builder - Instalar dependencias y compilar
# ----------------------------------------------------------------------------
FROM python:3.11-slim AS builder

# Variables de entorno para Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=1000 \
    PIP_CONNECT_TIMEOUT=1000

# Instalar dependencias del sistema necesarias para compilar paquetes
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar archivo de dependencias
COPY requirements.txt .

# Instalar dependencias básicas primero (sin Whisper)
RUN pip install --user --no-cache-dir --timeout=300 \
    fastapi>=0.115.0 \
    uvicorn[standard]>=0.32.0 \
    python-multipart>=0.0.12 \
    google-generativeai>=0.3.0 \
    pydantic>=2.9.2 \
    python-dotenv>=1.0.1 \
    requests>=2.31.0 \
    Pillow>=10.0.0

# Instalar Whisper desde GitHub en pasos separados para mejor manejo de errores
# Instalar dependencias de Whisper en pasos separados para evitar errores de I/O
RUN pip install --user --no-cache-dir --timeout=300 \
    more-itertools \
    tqdm || true

RUN pip install --user --no-cache-dir --timeout=300 \
    numpy || \
    (sleep 5 && pip install --user --no-cache-dir --timeout=300 numpy)

RUN pip install --user --no-cache-dir --timeout=300 \
    tiktoken || \
    (sleep 5 && pip install --user --no-cache-dir --timeout=300 tiktoken)

RUN pip install --user --no-cache-dir --timeout=300 \
    numba || \
    (sleep 5 && pip install --user --no-cache-dir --timeout=300 numba)

# Instalar torch por separado ya que es el más pesado
RUN pip install --user --no-cache-dir --timeout=600 \
    torch || \
    (sleep 10 && pip install --user --no-cache-dir --timeout=600 torch) || \
    (sleep 10 && pip install --user --no-cache-dir --timeout=600 torch)

# Luego instalar Whisper desde GitHub
RUN pip install --user --no-cache-dir --timeout=1000 --retries=3 \
    git+https://github.com/openai/whisper.git || \
    (echo "Reintentando instalación de Whisper..." && \
     sleep 10 && \
     pip install --user --no-cache-dir --timeout=1000 --retries=3 \
     git+https://github.com/openai/whisper.git)

# ----------------------------------------------------------------------------
# Stage 2: Runtime - Imagen final optimizada
# ----------------------------------------------------------------------------
FROM python:3.11-slim

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/home/appuser/.local/bin:$PATH

# Instalar solo dependencias de runtime necesarias
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    libjpeg62-turbo \
    zlib1g \
    libpng16-16 \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root para seguridad
RUN useradd -m -u 1000 appuser && \
    mkdir -p /app && \
    chown -R appuser:appuser /app

# Cambiar al usuario no-root
USER appuser

# Establecer directorio de trabajo
WORKDIR /app

# Copiar dependencias instaladas desde el builder
COPY --from=builder --chown=appuser:appuser /root/.local /home/appuser/.local

# Copiar código de la aplicación
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser requirements.txt ./

# Exponer puerto de la aplicación
EXPOSE 8000

# Health check para verificar que el servidor está funcionando
# Aumentar start-period a 60s para dar tiempo a que Whisper/Gemini se inicialicen si es necesario
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando por defecto para iniciar el servidor
# Usar --log-level info y --access-log para mejor debugging
# --no-server-header para evitar mostrar versión de uvicorn en headers
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info", "--access-log"]
