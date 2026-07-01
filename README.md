# 🎬 yt-dlp Web Downloader

Una aplicación web dockerizada para descargar vídeos y audio desde YouTube y plataformas compatibles con `yt-dlp`, con interfaz web intuitiva, progreso en tiempo real vía SSE, navegador de carpetas dinámico y soporte para NAS Linux.

## ✨ Características

- ✅ **Interfaz Web Moderna**: HTML5 + CSS3 + JavaScript (sin dependencias externas)
- ✅ **Progreso en Tiempo Real**: Server-Sent Events (SSE) para actualizaciones instantáneas
- ✅ **Múltiples Formatos**: MP4, MKV, WebM, MP3, M4A, WAV y más
- ✅ **Navegador de Carpetas**: Explorador integrado para seleccionar destinos
- ✅ **FastAPI Backend**: API REST moderna y documentada con Swagger
- ✅ **Dockerizado**: Fácil despliegue en cualquier servidor o NAS
- ✅ **Soporte NAS**: Integración con NAS montados (ReadyNAS, Synology, etc.)
- ✅ **Concurrencia Configurable**: Control de descargas simultáneas

## 📋 Requisitos

### Desarrollo Local

- **Python 3.12+**
- **FFmpeg** (sistema): Para procesar audio/video
- **uv** (gestor de paquetes): Instalación rápida y moderna

### Docker (Recomendado)

- **Docker** y **Docker Compose**
- **Conexión a Internet**: Para descargar imágenes

## 🚀 Instalación Rápida

### Opción 1: Docker (Recomendado)

```bash
# Clonar o descargar el proyecto
cd descargador-yt

# Copiar configuración
cp .env.example .env

# Iniciar con Docker Compose
docker-compose up -d

# Acceder a http://localhost:5000
```

### Opción 2: Desarrollo Local con uv

#### 1. Clonar y preparar

```bash
# Clonar proyecto
cd descargador-yt
```

#### 2. Instalar dependencias con uv

```bash
# Instalar uv si no lo tienes
pip install uv

# Sincronizar dependencias (crea .venv automáticamente)
uv sync

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate
```

#### 3. Instalar FFmpeg

**Windows**:
```bash
# Con Chocolatey
choco install ffmpeg

# O descargar desde: https://ffmpeg.org/download.html
```

**Linux**:
```bash
sudo apt-get install ffmpeg
```

**macOS**:
```bash
brew install ffmpeg
```

#### 4. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env según necesidad
```

#### 5. Iniciar aplicación

```bash
# Asegúrate que el entorno virtual está activado
# (si ya lo hiciste con uv sync, está activado)

# Opción 1: Ejecutar con uvicorn directamente
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload

# Opción 2: Ejecutar main.py
python main.py
```

Acceder a: **http://localhost:5000**

## 📚 API Documentation

### Endpoints Principales

#### Descargas

- **POST** `/api/download` - Iniciar descarga
  ```json
  {
    "url": "https://www.youtube.com/watch?v=...",
    "format": "mp4",
    "output_path": "Películas",
    "filename_template": "mi-video"
  }
  ```

- **GET** `/api/progress/{job_id}` - SSE stream de progreso
- **GET** `/api/status/{job_id}` - Estado de descarga
- **GET** `/api/formats` - Formatos permitidos

#### Navegación

- **GET** `/api/browse?path=...` - Listar carpeta
- **GET** `/api/browse/path-info?path=...` - Info de ruta

#### Información

- **GET** `/health` - Health check
- **GET** `/api/info` - Info de aplicación
- **GET** `/docs` - Documentación interactiva (Swagger)

## 🔧 Configuración (Variables de Entorno)

Crear archivo `.env`:

```env
# Ruta de descargas (local o NAS montado)
DOWNLOAD_ROOT=/mnt/readynas

# Puerto
PORT=5000
HOST=0.0.0.0

# Formatos permitidos
ALLOWED_FORMATS=mp4,webm,mkv,mp3,m4a,wav
DEFAULT_FORMAT=mp4

# Descargas simultáneas máximo
MAX_CONCURRENT_DOWNLOADS=3

# Debug
DEBUG=false
```

## 🐳 Docker Avanzado

### Con volumenes NAS

```bash
# Montar NAS en host (ejemplo Synology)
sudo mount -t nfs 192.168.1.100:/volume1/Media /mnt/nas

# Actualizar docker-compose.yml
volumes:
  - /mnt/nas:/downloads
```

### Con Nginx Reverse Proxy

```bash
# Iniciar con perfil nginx
docker-compose --profile with-nginx up -d
```

### Detener

```bash
docker-compose down
```

### Ver logs

```bash
docker-compose logs -f yt-dlp-downloader
```

## 📁 Estructura del Proyecto

```
descargador-yt/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Configuración
│   ├── routers/
│   │   ├── download.py      # Endpoint de descargas
│   │   └── browse.py        # Navegador de carpetas
│   └── services/
│       └── download_manager.py  # Lógica yt-dlp + SSE
├── static/
│   ├── style.css
│   └── script.js
├── templates/
│   └── index.html
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔐 Seguridad

- ⚠️ **No usar en internet público** sin autenticación
- 🛡️ Usar Nginx/Apache como reverse proxy con SSL
- 🔒 Limitar acceso por IP firewall
- 🔑 Agregar autenticación (futuro)

## 🐛 Troubleshooting

### No se descarga nada
```bash
# Verificar FFmpeg instalado
ffmpeg -version

# Ver logs de Docker
docker-compose logs -f yt-dlp-downloader
```

### Error: "Job no encontrado"
- Los jobs expiran tras completarse
- Actualizar página para ver nueva descarga

### Carpeta vacía en navegador
- Verificar permisos: `chmod 755 /mnt/readynas`
- Verificar ruta en `.env` DOWNLOAD_ROOT

## 📝 Dependencias

- **fastapi** 0.104.1 - Framework web
- **uvicorn** 0.24.0 - Servidor ASGI
- **yt-dlp** ≥2023.12.30 - Descargador
- **jinja2** 3.1.2 - Templates
- **pydantic-settings** 2.1.0 - Config
- **python-multipart** 0.0.6 - Form data
- **aiofiles** 23.2.1 - I/O async

## 🚀 Próximas Mejoras

- [ ] Autenticación multi-usuario
- [ ] Cola de descargas persistente
- [ ] Soporte de subtítulos automáticos
- [ ] Integración Jellyfin
- [ ] Dashboard de estadísticas
- [ ] API key de seguridad

## 📄 Licencia

MIT

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea rama (`git checkout -b feature/AmazingFeature`)
3. Commit cambios (`git commit -m 'Add AmazingFeature'`)
4. Push a rama (`git push origin feature/AmazingFeature`)
5. Abre Pull Request

## 📞 Soporte

- 📖 [Documentación FastAPI](https://fastapi.tiangolo.com/)
- 🎬 [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- 🐳 [Docker Docs](https://docs.docker.com/)

---

**Versión**: 1.0.0  
**Última actualización**: 2024
