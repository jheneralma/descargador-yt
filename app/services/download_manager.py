"""Servicio de descargas con yt-dlp y Server-Sent Events (SSE)."""

import asyncio
import json
import logging
import queue
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator, Optional

from yt_dlp import YoutubeDL

from app.config import settings

# Configurar logging
logger = logging.getLogger(__name__)

# Almacenar trabajos de descarga activos
jobs: dict[str, "DownloadJob"] = {}

# Límite de descargas simultáneas
download_semaphore = asyncio.Semaphore(settings.max_concurrent_downloads)


class DownloadJob:
    """Representa un trabajo de descarga."""
    
    def __init__(self, job_id: str, url: str, output_path: str, 
                 format_type: str, filename_template: Optional[str] = None):
        self.job_id = job_id
        self.url = url
        self.output_path = output_path
        self.format_type = format_type
        self.filename_template = filename_template or "%(title)s"
        self.queue: queue.Queue = queue.Queue()
        self.thread: Optional[threading.Thread] = None
        self.created_at = datetime.now()
        self.status = "pending"  # pending, downloading, completed, error
        
    def start(self):
        """Inicia el hilo de descarga."""
        self.thread = threading.Thread(target=self._download, daemon=True)
        self.thread.start()
        logger.info(f"Job {self.job_id} iniciado para URL: {self.url}")
        
    def _download(self):
        """Ejecuta la descarga con yt-dlp."""
        try:
            self.status = "downloading"
            self.queue.put({
                "type": "info",
                "message": f"Iniciando descarga: {self.url}",
                "timestamp": datetime.now().isoformat()
            })
            
            # Configuración de yt-dlp
            ydl_opts = self._build_ydl_options()
            
            # Descargar
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url])
            
            self.status = "completed"
            self.queue.put({
                "type": "complete",
                "message": "Descarga completada exitosamente",
                "timestamp": datetime.now().isoformat()
            })
            logger.info(f"Job {self.job_id} completado")
            
        except Exception as e:
            self.status = "error"
            error_msg = str(e)
            logger.error(f"Error en job {self.job_id}: {error_msg}")
            self.queue.put({
                "type": "error",
                "message": error_msg,
                "timestamp": datetime.now().isoformat()
            })
        finally:
            # Señal de fin
            self.queue.put(None)
    
    def _build_ydl_options(self) -> dict:
        """Construye las opciones de yt-dlp según el formato."""
        base_opts = {
            "format": self._get_format_string(),
            "outtmpl": f"{self.output_path}/{self.filename_template}.%(ext)s",
            "quiet": False,
            "no_warnings": False,
            "progress_hooks": [self._progress_hook],
            "socket_timeout": 30,
        }
        
        # Agregar post-procesadores según formato
        if self.format_type == "mp3":
            base_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        elif self.format_type in ["m4a", "wav"]:
            base_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": self.format_type,
                "preferredquality": "192",
            }]
        elif self.format_type in ["mkv", "webm"]:
            base_opts["postprocessors"] = [{
                "key": "FFmpegVideoConvertor",
                "preferedformat": self.format_type,
            }]
        
        return base_opts
    
    def _get_format_string(self) -> str:
        """Retorna el string de formato para yt-dlp según el tipo."""
        if self.format_type == "mp3":
            return "bestaudio/best"
        elif self.format_type in ["m4a", "wav"]:
            return "bestaudio/best"
        else:
            return "bestvideo+bestaudio/best"
    
    def _progress_hook(self, d):
        """Hook de progreso de yt-dlp."""
        if d["status"] == "downloading":
            self.queue.put({
                "type": "progress",
                "status": "downloading",
                "percent": d.get("_percent_str", "").strip() or "0%",
                "speed": d.get("_speed_str", "").strip() or "0 B/s",
                "eta": d.get("_eta_str", "").strip() or "desconocido",
                "downloaded": d.get("downloaded_bytes", 0),
                "total": d.get("total_bytes", 0),
                "timestamp": datetime.now().isoformat()
            })
        elif d["status"] == "finished":
            filename = d.get("filename", "archivo")
            self.queue.put({
                "type": "info",
                "message": f"Descarga completada: {Path(filename).name}",
                "timestamp": datetime.now().isoformat()
            })


def create_download_job(url: str, output_path: str, format_type: str,
                       filename_template: Optional[str] = None) -> str:
    """
    Crea un nuevo trabajo de descarga.
    
    Returns:
        job_id: ID único del trabajo
    """
    job_id = str(uuid.uuid4())
    job = DownloadJob(job_id, url, output_path, format_type, filename_template)
    jobs[job_id] = job
    job.start()
    return job_id


async def stream_progress(job_id: str) -> AsyncGenerator[str, None]:
    """
    Stream de progreso SSE para un trabajo.
    
    Yields:
        Eventos SSE como strings
    """
    job = jobs.get(job_id)
    if not job:
        yield f"data: {json.dumps({'type': 'error', 'message': 'Job no encontrado'})}\n\n"
        return
    
    try:
        while True:
            try:
                # Esperar evento con timeout
                item = await asyncio.get_event_loop().run_in_executor(
                    None, job.queue.get, True, 0.5
                )
                
                if item is None:  # Fin de descarga
                    yield f"data: {json.dumps({'type': 'done'})}\n\n"
                    break
                
                # Enviar evento SSE
                yield f"data: {json.dumps(item)}\n\n"
                
            except queue.Empty:
                # Keep-alive ping
                yield ":\n\n"
                
    except Exception as e:
        logger.error(f"Error en SSE stream {job_id}: {str(e)}")
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"


def get_job_status(job_id: str) -> Optional[dict]:
    """Obtiene el estado actual de un job."""
    job = jobs.get(job_id)
    if not job:
        return None
    return {
        "job_id": job_id,
        "status": job.status,
        "url": job.url,
        "created_at": job.created_at.isoformat(),
    }


def cleanup_jobs():
    """Limpia trabajos completados o con error."""
    jobs_to_remove = [
        job_id for job_id, job in jobs.items()
        if job.status in ["completed", "error"]
    ]
    for job_id in jobs_to_remove:
        del jobs[job_id]
    logger.info(f"Limpieza: {len(jobs_to_remove)} jobs removidos")
