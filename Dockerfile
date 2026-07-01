# Dockerfile para yt-dlp Web Downloader

FROM python:3.12-slim

# Establecer variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Instalar dependencias de sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar solo pyproject.toml para cachear dependencias
COPY pyproject.toml pyproject.toml

# Instalar dependencias (sin -e, sin necesitar el código fuente)
RUN pip install --upgrade pip uv && \
    uv pip install --system \
        fastapi uvicorn[standard] yt-dlp jinja2 python-multipart aiofiles pydantic-settings

# Copiar el resto del proyecto
COPY . .

# Crear directorio de descargas
RUN mkdir -p /downloads

# Exponer puerto
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Comando de inicio
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]
