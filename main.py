#!/usr/bin/env python
"""
yt-dlp Web Downloader - Punto de entrada
Ejecutar con: python main.py
"""

import os
import sys
import uvicorn
from pathlib import Path

# Agregar directorio del proyecto al path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    # Importar después de agregar al path
    from app.config import settings
    
    print(f"""
    ╔═══════════════════════════════════════════════════════════════╗
    ║         🎬 yt-dlp Web Downloader v1.0.0                       ║
    ╚═══════════════════════════════════════════════════════════════╝
    
    🚀 Iniciando servidor...
    📍 URL: http://{settings.host}:{settings.port}
    📚 Docs: http://{settings.host}:{settings.port}/docs
    📁 Descargas: {settings.download_root}
    """)
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info",
    )

