"""Rutas para navegación de carpetas."""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["browse"])


class FileInfo(BaseModel):
    """Información de un archivo o carpeta."""
    name: str
    path: str
    type: str  # "file" o "directory"
    size: int = 0  # En bytes
    is_dir: bool


class BrowseResponse(BaseModel):
    """Respuesta de navegación de carpetas."""
    current_path: str
    parent_path: str | None
    items: list[FileInfo]


def _validate_path(requested_path: str) -> Path:
    """Valida que la ruta solicitada esté dentro de download_root."""
    base = settings.download_path
    
    if not requested_path:
        return base
    
    # Construir ruta solicitada
    full_path = (base / requested_path).resolve()
    
    # Verificar que esté dentro de download_root
    try:
        full_path.relative_to(base.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Acceso denegado: ruta fuera de download_root")
    
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="Ruta no encontrada")
    
    return full_path


@router.get("/browse", response_model=BrowseResponse)
async def browse_folder(path: str = ""):
    """
    Navega por las carpetas dentro de download_root.
    
    - **path**: Ruta relativa dentro de download_root (vacío para raíz)
    
    Returns:
        Lista de archivos y carpetas
    """
    try:
        current = _validate_path(path)
        
        if not current.is_dir():
            raise HTTPException(status_code=400, detail="La ruta debe ser un directorio")
        
        items = []
        for item in sorted(current.iterdir()):
            if item.is_dir():
                items.append(FileInfo(
                    name=item.name,
                    path=str(item.relative_to(settings.download_path)),
                    type="directory",
                    is_dir=True,
                ))
            else:
                items.append(FileInfo(
                    name=item.name,
                    path=str(item.relative_to(settings.download_path)),
                    type="file",
                    size=item.stat().st_size,
                    is_dir=False,
                ))
        
        # Calcular ruta padre
        parent_path = None
        if current != settings.download_path:
            parent = current.parent
            if parent != settings.download_path:
                parent_path = str(parent.relative_to(settings.download_path))
        
        return BrowseResponse(
            current_path=path or "/",
            parent_path=parent_path,
            items=items
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error navegando carpeta: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/browse/path-info")
async def get_path_info(path: str = ""):
    """Obtiene información de una ruta específica."""
    try:
        full_path = _validate_path(path)
        
        return {
            "path": path or "/",
            "full_path": str(full_path),
            "is_directory": full_path.is_dir(),
            "exists": True,
            "size": full_path.stat().st_size if full_path.is_file() else None,
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo info de ruta: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
