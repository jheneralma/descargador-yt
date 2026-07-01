---
name: yt-dlp-webui-downloader
description: >
  Skill para construir una aplicación web dockerizada de descarga de vídeos/audio con yt-dlp,
  FastAPI, SSE para progreso en tiempo real, y navegador de carpetas dinámico sobre un NAS montado.
  Usar cuando el usuario quiera crear, modificar o ampliar un descargador web de YouTube/plataformas
  compatibles con yt-dlp, orientado a integrarse con Jellyfin o cualquier NAS Linux. También usar
  cuando el usuario mencione: descargador web, yt-dlp, Flask/FastAPI downloader, Jellyfin downloader,
  descarga de vídeo en Docker, progreso SSE de descarga, o navegador de carpetas NAS.
---

# yt-dlp Web Downloader — Skill de Desarrollo

Aplicación web dockerizada para descargar vídeos y audio desde YouTube y plataformas compatibles
con `yt-dlp`, con interfaz web accesible desde navegador, progreso en tiempo real vía SSE,
navegador de carpetas dinámico sobre un NAS montado, y gestión de dependencias con `uv`.

---

## 🗂️ Estructura del proyecto

```
yt-dlp-webui/
├── app/
│   ├── __init__.py
│   ├── main.py               # Entrypoint FastAPI
│   ├── routers/
│   │   ├── download.py       # POST /download, GET /progress/{job_id}
│   │   └── browse.py         # GET /browse
│   ├── services/
│   │   └── download_manager.py  # Lógica yt-dlp + SSE
│   └── config.py             # Variables de entorno / Settings
├── static/
│   ├── style.css
│   └── script.js
├── templates/
│   └── index.html
├── pyproject.toml            # Gestionado por uv
├── uv.lock
├── Dockerfile
├── docker-compose.yml        # Opcional, para desarrollo local
├── .env.example
└── README.md
```

---

## ⚙️ Stack tecnológico

| Capa | Tecnología | Motivo |
|---|---|---|
| Backend | **FastAPI** | Async nativo, SSE fácil, tipado |
| Servidor ASGI | **Uvicorn** | Recomendado para FastAPI |
| Descarga | **yt-dlp** (módulo Python) | Más actualizado que youtube-dl |
| Audio/Video | **ffmpeg** (sistema) | Combinar streams, convertir MP3 |
| Frontend | HTML + CSS + JS plano | Sin dependencias pesadas |
| Progreso | **Server-Sent Events (SSE)** | Unidireccional, sin overhead WS |
| Templates | **Jinja2** | Incluido con FastAPI |
| Gestor paquetes | **uv** | Rápido, moderno, compatible venv |
| Python | **3.12+** (compatible 3.14) | Requisito del usuario |
| Contenedor | **Docker** | Despliegue en VM Jellyfin |

---

## 📦 Dependencias del proyecto

### Añadir con `uv add` (entorno virtual activo)

```bash
uv add fastapi
uv add "uvicorn[standard]"
uv add yt-dlp
uv add jinja2
uv add python-multipart      # Para form data en FastAPI
uv add aiofiles              # Servir archivos estáticos async
```

### Dependencias de sistema (en el contenedor / máquina)
```bash
apt-get install -y ffmpeg
```

> `ffmpeg` NO se gestiona con uv. Se instala a nivel de sistema en el Dockerfile.

---

## 🔧 Variables de entorno

Definir en `.env` (copiar desde `.env.example`):

```env
DOWNLOAD_ROOT=/mnt/readynas
PORT=5000
ALLOWED_FORMATS=mp4,webm,mp3,m4a
DEFAULT_FORMAT=mp4
```

Cargar en `app/config.py` usando `pydantic-settings`:

```bash
uv add pydantic-settings
```

```python
# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    download_root: str = "/mnt/readynas"
    port: int = 5000
    allowed_formats: str = "mp4,webm,mp3,m4a"
    default_format: str = "mp4"

    @property
    def allowed_formats_list(self) -> list[str]:
        return self.allowed_formats.split(",")

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## 🧠 Arquitectura de descarga con SSE

### Flujo general

```
POST /download  →  crea job_id  →  lanza hilo de descarga
GET /progress/{job_id}  →  stream SSE con eventos de progreso
```

### `app/services/download_manager.py`

```python
import asyncio, json, queue, threading, uuid
from yt_dlp import YoutubeDL
from app.config import settings

jobs: dict[str, queue.Queue] = {}

def start_download(job_id: str, url: str, dest_path: str,
                   fmt: str, rename: str | None, playlist: bool):
    q = queue.Queue()
    jobs[job_id] = q

    def progress_hook(d):
        if d["status"] == "downloading":
            q.put({"type": "progress",
                   "percent": d.get("_percent_str", "").strip(),
                   "speed": d.get("_speed_str", ""),
                   "eta": d.get("_eta_str", "")})
        elif d["status"] == "finished":
            q.put({"type": "complete", "filename": d.get("filename", "")})

    def run():
        ydl_opts = {
            "format": "bestvideo+bestaudio/best" if fmt != "mp3" else "bestaudio/best",
            "outtmpl": f"{dest_path}/{rename or '%(title)s'}.%(ext)s",
            "noplaylist": not playlist,
            "progress_hooks": [progress_hook],
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
            }] if fmt == "mp3" else [{
                "key": "FFmpegVideoConvertor",
                "preferedformat": fmt,
            }],
        }
        with YoutubeDL(ydl_opts) as ydl:
            try:
                ydl.download([url])
            except Exception as e:
                q.put({"type": "error", "message": str(e)})
        q.put(None)  # Señal de fin

    threading.Thread(target=run, daemon=True).start()

async def stream_progress(job_id: str):
    q = jobs.get(job_id)
    if not q:
        yield f"data: {json.dumps({'type': 'error', 'message': 'Job no encontrado'})}\n\n"
        return
    while True:
        try:
            item = await asyncio.get_event_loop().run_in_executor(None, q.get, True, 1.0)
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"
        except queue.Empty:
            yield "data: {\"type\": \"ping\"}\n\n"  # Keep-alive
```

---

## 🗂️ Navegador de carpetas (`/browse`)

```python
# app/routers/browse.py
from fastapi import APIRouter, Query, HTTPException
from pathlib import Path
from app.config import settings

router = APIRouter()

@router.get("/browse")
def browse(path: str = Query(default="")):
    root = Path(settings.download_root).resolve()
    target = (root / path).resolve()

    # Seguridad: evitar path traversal
    if not str(target).startswith(str(root)):
        raise HTTPException(status_code=403, detail="Acceso denegado")
    if not target.is_dir():
        raise HTTPException(status_code=404, detail="Carpeta no encontrada")

    subdirs = [d.name for d in sorted(target.iterdir()) if d.is_dir()]
    relative = str(target.relative_to(root))
    parent = str(target.parent.relative_to(root)) if target != root else None

    return {
        "current": relative if relative != "." else "",
        "parent": parent if parent != "." else "",
        "dirs": subdirs,
    }
```

---

## 🌐 Endpoint de descarga (`/download`)

```python
# app/routers/download.py
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uuid
from app.services.download_manager import start_download, stream_progress, jobs

router = APIRouter()

class DownloadRequest(BaseModel):
    url: str
    dest_path: str
    format: str = "mp4"
    rename: str | None = None
    playlist: bool = False

@router.post("/download")
def create_download(req: DownloadRequest):
    job_id = str(uuid.uuid4())
    start_download(job_id, req.url, req.dest_path,
                   req.format, req.rename, req.playlist)
    return {"job_id": job_id}

@router.get("/progress/{job_id}")
async def progress(job_id: str):
    return StreamingResponse(
        stream_progress(job_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

---

## 🖥️ Frontend (`static/script.js`) — patrón SSE

```javascript
async function startDownload() {
    const payload = {
        url: document.getElementById("url").value,
        dest_path: currentPath,
        format: document.getElementById("format").value,
        rename: document.getElementById("rename").value || null,
        playlist: document.getElementById("playlist").checked,
    };

    const res = await fetch("/download", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    const { job_id } = await res.json();

    const source = new EventSource(`/progress/${job_id}`);
    source.onmessage = (e) => {
        const data = JSON.parse(e.data);
        if (data.type === "progress") {
            updateProgressBar(data.percent, data.speed, data.eta);
        } else if (data.type === "complete") {
            source.close();
            showSuccess(data.filename);
        } else if (data.type === "error") {
            source.close();
            showError(data.message);
        }
    };
}
```

---

## 🐳 Dockerfile

```dockerfile
FROM python:3.12-slim

# Sistema: ffmpeg + uv
RUN apt-get update && apt-get install -y ffmpeg curl && \
    curl -LsSf https://astral.sh/uv/install.sh | sh && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

ENV PATH="/root/.cargo/bin:$PATH"

WORKDIR /app

# Copiar archivos de dependencias primero (cache de capas)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copiar el resto del código
COPY . .

EXPOSE 5000

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]
```

> **Nota**: Se usa `uv sync --frozen` para respetar exactamente el `uv.lock` generado en desarrollo.
> La imagen base es `python:3.12-slim` para compatibilidad estable en producción Docker, aunque
> el código es compatible con Python 3.14.

---

## 📋 README.md — secciones obligatorias

El README debe incluir estas secciones en este orden:

1. **Descripción** — qué hace la app y para qué sirve.
2. **Requisitos previos** — Python 3.12+, uv, Docker, ffmpeg local (solo para dev sin Docker).
3. **Instalación y desarrollo local**
   - Crear entorno: `uv venv` + activación.
   - Añadir dependencias con `uv add <dependencia>` (listar todas).
   - Arrancar en local: `uv run uvicorn app.main:app --reload`.
4. **Variables de entorno** — tabla con nombre, valor por defecto y descripción.
5. **Uso con Docker**
   - Build, save, load, run (con el volumen del NAS).
   - `docker-compose.yml` opcional.
6. **Despliegue en VM Jellyfin** — pasos para copiar y lanzar en la VM.
7. **Estructura del proyecto** — árbol de archivos con descripción breve de cada uno.
8. **Ampliaciones futuras** — lista de posibles mejoras.

---

## ✅ Checklist de implementación

- [ ] `app/config.py` con `pydantic-settings` y `.env`
- [ ] `app/main.py` monta routers, sirve estáticos y templates
- [ ] `app/routers/browse.py` con validación path traversal
- [ ] `app/routers/download.py` con POST y SSE GET
- [ ] `app/services/download_manager.py` con hilo + queue + hooks yt-dlp
- [ ] `templates/index.html` con formulario completo
- [ ] `static/script.js` con EventSource y navegador de carpetas
- [ ] `static/style.css` limpio y responsive
- [ ] `Dockerfile` con uv, ffmpeg y `uv sync --frozen`
- [ ] `.env.example` con todas las variables documentadas
- [ ] `README.md` con secciones definidas arriba
- [ ] Validación de rutas en `/browse` (no salir de `DOWNLOAD_ROOT`)
- [ ] Manejo de errores en SSE (timeout, URL inválida, formato no soportado)

---

## ⚠️ Consideraciones importantes

**Seguridad**
- Siempre resolver y comparar rutas con `.resolve()` antes de validar que están dentro de `DOWNLOAD_ROOT`.
- No exponer la app a internet sin autenticación básica.

**Compatibilidad Python 3.14**
- Usar `str | None` en lugar de `Optional[str]` (sintaxis moderna).
- Evitar APIs deprecadas en versiones anteriores a 3.10.
- `uv` gestiona el entorno correctamente con cualquier versión 3.10+.

**yt-dlp como módulo Python**
- Usar `from yt_dlp import YoutubeDL` en lugar de subprocess para mejor integración con los hooks de progreso.
- Actualizar yt-dlp regularmente: `uv add yt-dlp --upgrade`.

**SSE y proxies**
- Añadir header `X-Accel-Buffering: no` para evitar que Nginx bufferice los eventos.
- Implementar ping periódico para mantener la conexión viva (ver `download_manager.py`).

**ffmpeg en Docker**
- Debe estar instalado en la imagen, no gestionado por uv.
- Verificar con `ffmpeg -version` dentro del contenedor tras el build.
