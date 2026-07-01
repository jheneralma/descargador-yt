"""Rutas de descarga."""

import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.config import settings
from app.services import download_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["download"])


class DownloadRequest(BaseModel):
    """Modelo de solicitud de descarga."""
    url: str
    format: str = settings.default_format
    output_path: str = ""
    filename_template: Optional[str] = None


class DownloadResponse(BaseModel):
    """Modelo de respuesta de descarga iniciada."""
    job_id: str
    message: str


@router.post("/download", response_model=DownloadResponse)
async def start_download(request: DownloadRequest):
    """
    Inicia una descarga.
    
    - **url**: URL del vídeo a descargar
    - **format**: Formato (mp4, mp3, mkv, webm, etc.)
    - **output_path**: Ruta relativa dentro de download_root
    - **filename_template**: Plantilla de nombre de archivo
    
    Returns:
        job_id: ID único para rastrear el progreso
    """
    # Validar formato
    if request.format not in settings.allowed_formats_list:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no permitido. Formatos permitidos: {', '.join(settings.allowed_formats_list)}"
        )
    
    # Construir ruta de salida
    output_dir = settings.download_path
    if request.output_path:
        output_dir = output_dir / request.output_path
        output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        job_id = download_manager.create_download_job(
            url=request.url,
            output_path=str(output_dir),
            format_type=request.format,
            filename_template=request.filename_template
        )
        
        return DownloadResponse(
            job_id=job_id,
            message=f"Descarga iniciada. Job ID: {job_id}"
        )
        
    except Exception as e:
        logger.error(f"Error iniciando descarga: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/progress/{job_id}")
async def stream_progress(job_id: str):
    """
    Stream SSE del progreso de una descarga.
    
    Se conecta con SSE para recibir actualizaciones en tiempo real.
    """
    job_status = download_manager.get_job_status(job_id)
    if not job_status:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    
    return StreamingResponse(
        download_manager.stream_progress(job_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Para nginx
            "Connection": "keep-alive",
        }
    )


@router.get("/status/{job_id}")
async def get_download_status(job_id: str):
    """Obtiene el estado actual de una descarga."""
    status = download_manager.get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job no encontrado")
    return status


@router.get("/formats")
async def get_allowed_formats():
    """Retorna los formatos de descarga permitidos."""
    return {
        "allowed_formats": settings.allowed_formats_list,
        "default_format": settings.default_format,
        "max_concurrent_downloads": settings.max_concurrent_downloads,
    }
