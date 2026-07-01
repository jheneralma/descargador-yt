"""Configuración de la aplicación con variables de entorno."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración de la aplicación usando pydantic-settings."""
    
    # Ruta de descarga (raíz del NAS o carpeta local)
    download_root: str = "/mnt/readynas"
    
    # Puerto de la aplicación
    port: int = 5000
    
    # Host de la aplicación
    host: str = "0.0.0.0"
    
    # Formatos permitidos para descargar
    allowed_formats: str = "mp4,webm,mkv,mp3,m4a,wav"
    
    # Formato por defecto
    default_format: str = "mp4"
    
    # Debug mode
    debug: bool = False
    
    # Máximo de descargas simultáneas
    max_concurrent_downloads: int = 3
    
    @property
    def allowed_formats_list(self) -> list[str]:
        """Retorna lista de formatos permitidos."""
        return [fmt.strip() for fmt in self.allowed_formats.split(",")]
    
    @property
    def download_path(self) -> Path:
        """Retorna la ruta de descarga como Path object."""
        path = Path(self.download_root)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    class Config:
        """Configuración de pydantic."""
        env_file = ".env"
        env_file_encoding = "utf-8"


# Instancia global de configuración
settings = Settings()
