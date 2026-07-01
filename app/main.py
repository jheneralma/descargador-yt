"""Aplicación FastAPI principal - yt-dlp Web Downloader."""

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import settings
from app.routers import download, browse

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="yt-dlp Web Downloader",
    description="Descargador web de vídeos/audio con yt-dlp, FastAPI y SSE en tiempo real",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(download.router)
app.include_router(browse.router)

# Montar archivos estáticos
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Ruta raíz para servir index.html
@app.get("/")
async def root():
    """Página principal - sirve index.html."""
    template_path = Path(__file__).parent.parent / "templates" / "index.html"
    if template_path.exists():
        return FileResponse(template_path)
    return {"message": "yt-dlp Web Downloader - API activa"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": __version__,
        "download_root": settings.download_root,
        "max_concurrent_downloads": settings.max_concurrent_downloads,
    }


@app.get("/api/info")
async def get_app_info():
    """Información de la aplicación."""
    return {
        "name": "yt-dlp Web Downloader",
        "version": __version__,
        "allowed_formats": settings.allowed_formats_list,
        "default_format": settings.default_format,
        "download_root": settings.download_root,
    }


@app.on_event("startup")
async def startup_event():
    """Evento de inicio de la aplicación."""
    logger.info(f"🚀 yt-dlp Web Downloader iniciado")
    logger.info(f"   Host: {settings.host}:{settings.port}")
    logger.info(f"   Download Root: {settings.download_root}")
    logger.info(f"   Formatos permitidos: {', '.join(settings.allowed_formats_list)}")
    logger.info(f"   API Docs: http://{settings.host}:{settings.port}/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Evento de cierre de la aplicación."""
    logger.info("🛑 yt-dlp Web Downloader detenido")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )
