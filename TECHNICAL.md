# 🔧 Guía Técnica - yt-dlp Web Downloader

## 📊 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                      Cliente Web                             │
│  (Browser - http://localhost:5000)                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Interfaz: HTML5 + CSS3 + JavaScript                 │   │
│  │ - Formulario de descarga                             │   │
│  │ - Navegador de carpetas (modal)                      │   │
│  │ - SSE EventSource para progreso                      │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP + SSE
                     │
┌────────────────────▼────────────────────────────────────────┐
│               FastAPI Backend                               │
│  (uvicorn - 0.0.0.0:5000)                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ app/main.py - FastAPI app                            │  │
│  │   - CORS middleware                                  │  │
│  │   - Static files (CSS, JS)                           │  │
│  │   - Template serving (Jinja2)                        │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ API Routers                                          │  │
│  │ ┌──────────────────┐    ┌──────────────────────────┐ │  │
│  │ │ download.py      │    │ browse.py                │ │  │
│  │ ├─POST /download  │    ├─GET /browse             │ │  │
│  │ ├─GET /progress   │    └──────────────────────────┘ │  │
│  │ ├─GET /status     │                                 │  │
│  │ └─GET /formats    │                                 │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Services                                             │  │
│  │ ┌──────────────────────────────────────────────────┐ │  │
│  │ │ download_manager.py                              │ │  │
│  │ ├─create_download_job()    → Thread + Queue       │ │  │
│  │ ├─stream_progress()         → AsyncGenerator SSE  │ │  │
│  │ ├─get_job_status()          → Job metadata        │ │  │
│  │ └─cleanup_jobs()            → Limpieza histórico  │ │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Configuration                                        │  │
│  │ config.py - Pydantic Settings                       │  │
│  │ - DOWNLOAD_ROOT, PORT, ALLOWED_FORMATS             │  │
│  │ - .env file integration                             │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────┬───────────────────────────────────────┘
                     │ subprocess + FFmpeg
                     │
┌────────────────────▼───────────────────────────────────────┐
│                System Services                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ yt-dlp (Python module)                               │  │
│  │  - Download logic                                    │  │
│  │  - Progress hooks                                    │  │
│  │  - Format selection                                  │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ FFmpeg (System binary)                               │  │
│  │  - Audio extraction (MP3, M4A, WAV)                 │  │
│  │  - Video conversion (MP4, MKV, WebM)               │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Filesystem                                           │  │
│  │  - /downloads (Docker) o DOWNLOAD_ROOT (config)    │  │
│  │  - Carpetas y subcarpetas navegables                │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
```

## 🔄 Flujo de Descarga

```
1. Usuario → Formulario web
   - URL: https://www.youtube.com/watch?v=...
   - Formato: mp4
   - Ruta: Películas/Acción
   - Nombre: mi-película

2. Frontend → POST /api/download
   {
     "url": "...",
     "format": "mp4",
     "output_path": "Películas/Acción",
     "filename_template": "mi-película"
   }

3. Backend → start_download()
   - Valida formato ✓
   - Crea DownloadJob (ID único)
   - Lanza thread con yt-dlp
   - Retorna job_id al cliente

4. Frontend → GET /api/progress/{job_id} (SSE)
   - Abre EventSource
   - Escucha eventos en tiempo real

5. Backend → DownloadJob._download()
   - Configura yt-dlp (formato, ruta)
   - Registra progress_hook
   - Descarga y procesa (FFmpeg si necesario)
   - Envía eventos SSE al queue

6. Thread → SSE Stream
   Events:
   - { type: "info", message: "Iniciando..." }
   - { type: "progress", percent: "25%", speed: "1.2MB/s", eta: "2m 30s" }
   - { type: "progress", percent: "50%", ... }
   - { type: "complete", message: "Descargado: video.mp4" }
   - { type: "done" } → Cierra stream

7. Frontend → Actualiza UI
   - Barra de progreso
   - Velocidad y ETA
   - Mensajes
   - Mueve a historial al completar
```

## 📁 Estructura de Archivos

```
descargador-yt/
├── app/                          # Paquete principal
│   ├── __init__.py              # Metadata (version, author)
│   ├── main.py                  # FastAPI app + routes
│   ├── config.py                # Pydantic settings (env vars)
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── download.py          # POST /download, GET /progress, /status, /formats
│   │   └── browse.py            # GET /browse, /browse/path-info
│   └── services/
│       ├── __init__.py
│       └── download_manager.py  # DownloadJob + SSE streaming logic
│
├── static/                       # Archivos estáticos
│   ├── style.css                # Estilos (responsive, dark mode ready)
│   └── script.js                # Lógica frontend (no deps)
│
├── templates/                    # HTML templates
│   └── index.html               # Interfaz principal
│
├── pyproject.toml               # Definición proyecto + deps (uv/pip)
├── uv.lock                      # Lockfile reproducible
├── Dockerfile                   # Imagen Docker (Python 3.12 + FFmpeg)
├── docker-compose.yml           # Stack (downloader + nginx opcional)
├── main.py                      # Entry point alternativo (python main.py)
├── .env.example                 # Template variables entorno
├── .gitignore                   # Archivos a ignorar (venv, __pycache__, etc)
├── README.md                    # Documentación usuario
└── TECHNICAL.md                 # Este archivo
```

## 🔗 Endpoints API

### Descargas
```
POST /api/download
├─ Request: { url, format, output_path?, filename_template? }
├─ Response: { job_id, message }
└─ Error: 400 (formato inválido), 500 (error general)

GET /api/progress/{job_id}
├─ Type: text/event-stream (SSE)
├─ Events: 
│  ├─ info: { type, message, timestamp }
│  ├─ progress: { type, percent, speed, eta, downloaded, total }
│  ├─ complete: { type, message }
│  ├─ error: { type, message }
│  └─ done: Cierra stream
└─ Error: 404 (job no encontrado)

GET /api/status/{job_id}
├─ Response: { job_id, status, url, created_at }
└─ Error: 404 (job no encontrado)

GET /api/formats
└─ Response: { allowed_formats[], default_format, max_concurrent_downloads }
```

### Navegación
```
GET /api/browse?path=...
├─ Response: { current_path, parent_path?, items[] }
│  └─ items: [{ name, path, type, size?, is_dir }, ...]
└─ Error: 403 (acceso denegado), 404 (no encontrado), 400 (no es dir)

GET /api/browse/path-info?path=...
├─ Response: { path, full_path, is_directory, exists, size? }
└─ Error: 403, 404, 500
```

### Info
```
GET /health
└─ Response: { status, version, download_root, max_concurrent_downloads }

GET /api/info
└─ Response: { name, version, allowed_formats[], default_format, download_root }

GET /docs
└─ Swagger UI interactiva

GET /redoc
└─ ReDoc (alternativa documentación)
```

## ⚙️ Variables de Entorno

```env
DOWNLOAD_ROOT=/mnt/readynas           # Ruta base descargas
PORT=5000                             # Puerto escucha
HOST=0.0.0.0                          # Host escucha
ALLOWED_FORMATS=mp4,webm,mkv,...      # Formatos permitidos
DEFAULT_FORMAT=mp4                    # Formato por defecto
DEBUG=false                           # Debug mode (reload)
MAX_CONCURRENT_DOWNLOADS=3            # Descargas simultáneas máx
```

## 🐳 Docker

### Build & Run
```bash
# Build imagen
docker build -t yt-dlp-downloader .

# Run container
docker run -p 5000:5000 \
  -v /path/to/downloads:/downloads \
  -e DOWNLOAD_ROOT=/downloads \
  yt-dlp-downloader

# Con docker-compose
docker-compose up -d
```

### Volumes Recomendados
```yaml
volumes:
  - ./downloads:/downloads           # Local
  - /mnt/nas/Media:/downloads       # NAS montado
```

## 🔐 Seguridad

- ⚠️ NO exponerdirectamente en internet
- 🛡️ Usar Nginx/Apache como reverse proxy con SSL
- 🔒 Considerar autenticación (JWT, OAuth)
- 🚫 Limitar por IP firewall
- 📝 Validar inputs (URLs, paths)

## 📈 Performance

- **Concurrencia**: Máx 3 descargas simultáneas (configurable)
- **SSE**: Ping cada 500ms (keep-alive)
- **Memory**: ~50MB + memoria streaming (varía con video)
- **CPU**: Bajo en descarga, alto en FFmpeg post-processing

## 🐛 Debug

### Logs locales
```bash
# Con reload development
python -m uvicorn app.main:app --reload --log-level debug

# Ver logs completos
tail -f /var/log/docker-compose/yt-dlp.log
```

### Logs Docker
```bash
docker-compose logs -f yt-dlp-downloader
docker logs -f yt-dlp-downloader
```

### Endpoints debug
```bash
# Health check
curl http://localhost:5000/health

# Info aplicación
curl http://localhost:5000/api/info

# Swagger docs
open http://localhost:5000/docs
```

## 🚀 Deployments Típicos

### Local Development
```bash
source venv/bin/activate
python main.py
```

### Docker Dev
```bash
docker-compose up
# http://localhost:5000
```

### Producción (con Nginx)
```bash
docker-compose --profile with-nginx up -d
# http://localhost (puerto 80)
```

### NAS Synology/ReadyNAS
```bash
# Mount NAS
sudo mount -t nfs nas-ip:/share /mnt/nas

# Update .env
DOWNLOAD_ROOT=/mnt/nas

# Run
docker-compose up -d
```

## 📚 Referencia Dependencias

| Paquete | Versión | Propósito |
|---------|---------|----------|
| fastapi | 0.104.1 | Framework web |
| uvicorn | 0.24.0 | Servidor ASGI |
| yt-dlp | ≥2023.12.30 | Descargador |
| jinja2 | 3.1.2 | Templates |
| python-multipart | 0.0.6 | Form data |
| aiofiles | 23.2.1 | I/O async |
| pydantic-settings | 2.1.0 | Config |

---

**Última actualización**: 2024
**Versión**: 1.0.0
