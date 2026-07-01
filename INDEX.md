# 📚 Documentación Completa - yt-dlp Web Downloader

## 📖 Índice de Documentación

### 🚀 Para empezar rápido
- **[QUICKSTART.md](QUICKSTART.md)** - Inicio en 2 minutos (Docker o Python)

### 📖 Guías principales
- **[README.md](README.md)** - Documentación completa y detallada
- **[TECHNICAL.md](TECHNICAL.md)** - Guía técnica avanzada (arquitectura, flujos)
- **[API_EXAMPLES.md](API_EXAMPLES.md)** - Ejemplos de uso con curl y Python

### ⚙️ Archivos de configuración
- **[.env.example](.env.example)** - Variables de entorno (copia a .env)
- **[pyproject.toml](pyproject.toml)** - Definición de proyecto + dependencias (uv)
- **[uv.lock](uv.lock)** - Lockfile de dependencias (reproducible)
- **[UV.md](UV.md)** - Guía de uso de uv
- **[Dockerfile](Dockerfile)** - Definición imagen Docker
- **[docker-compose.yml](docker-compose.yml)** - Stack completo
- **[nginx.conf](nginx.conf)** - Reverse proxy (opcional)

---

## 🎯 Propósito del Proyecto

Aplicación web **dockerizada** para descargar vídeos y audio desde YouTube/plataformas compatibles con yt-dlp, con:
- ✅ Interfaz web moderna y responsiva
- ✅ Progreso en tiempo real (SSE)
- ✅ Navegador de carpetas integrado
- ✅ API REST documentada
- ✅ Soporte NAS
- ✅ Multiformato (MP4, MKV, MP3, etc.)
- ✅ Deployment en Docker

---

## 💻 Stack Tecnológico

| Componente | Tecnología | Versión |
|-----------|------------|---------|
| **Backend** | FastAPI | 0.104.1 |
| **Servidor** | Uvicorn | 0.24.0 |
| **Descarga** | yt-dlp | ≥2023.12.30 |
| **Procesamiento** | FFmpeg | sistema |
| **Config** | pydantic-settings | 2.1.0 |
| **Frontend** | HTML5 + CSS3 + JS | - |
| **Progreso** | Server-Sent Events | - |
| **Contenedor** | Docker | - |
| **Python** | 3.12+ | - |

---

## 📁 Estructura del Proyecto

```
descargador-yt/
├── 📂 app/                      Backend FastAPI
│   ├── main.py                Punto entrada + rutas estáticas
│   ├── config.py              Configuración (pydantic)
│   ├── 📂 routers/
│   │   ├── download.py        Endpoints: POST /download, GET /progress
│   │   └── browse.py          Endpoints: GET /browse
│   └── 📂 services/
│       └── download_manager.py   Lógica yt-dlp + SSE
│
├── 📂 static/                   Archivos estáticos
│   ├── style.css              Estilos (responsive)
│   └── script.js              Lógica JavaScript
│
├── 📂 templates/                Templates HTML
│   └── index.html             Interfaz web
│
├── 🐳 Dockerfile              Imagen Docker (Python 3.12 + FFmpeg)
├── 🐳 docker-compose.yml      Stack (downloader + nginx opcional)
├── main.py                    Entry point alternativo
├── pyproject.toml             Dependiciones (uv)
├── uv.lock                    Lockfile reproducible
├── .env.example               Template .env
└── 📖 Documentación
    ├── README.md              Doc principal
    ├── QUICKSTART.md          Inicio rápido
    ├── TECHNICAL.md           Guía técnica
    ├── API_EXAMPLES.md        Ejemplos curl/Python
    ├── INDEX.md               Este archivo
    └── nginx.conf             Config nginx
```

---

## 🚀 Instalación (3 opciones)

### ⚡ Opción 1: Docker Compose (Recomendado)
```bash
cd descargador-yt
cp .env.example .env
docker-compose up -d
# http://localhost:5000
```

### 🐍 Opción 2: Python Local (con uv)
```bash
# Instalar uv
pip install uv

# Sincronizar (crea .venv + instala deps)
uv sync

# Activar entorno
source .venv/bin/activate  # Linux/macOS
# o .venv\Scripts\activate en Windows

# Ejecutar
python main.py
# http://localhost:5000
```

### 🎯 Opción 3: Desarrollo (con reload)
```bash
pip install -e .
uvicorn app.main:app --reload
# http://localhost:5000
```

---

## 🌐 Endpoints Principales

### Descargas
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| **POST** | `/api/download` | Iniciar descarga |
| **GET** | `/api/progress/{job_id}` | Stream SSE progreso |
| **GET** | `/api/status/{job_id}` | Estado descarga |
| **GET** | `/api/formats` | Formatos permitidos |

### Navegación
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| **GET** | `/api/browse` | Listar carpeta |
| **GET** | `/api/browse/path-info` | Info ruta |

### Info
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| **GET** | `/health` | Health check |
| **GET** | `/api/info` | Info app |
| **GET** | `/docs` | Swagger UI |

---

## 📊 Flujo de Funcionamiento

```
1️⃣ Usuario abre http://localhost:5000
   ↓
2️⃣ Carga HTML + CSS + JavaScript
   ↓
3️⃣ Usuario ingresa URL + selecciona formato
   ↓
4️⃣ POST /api/download
   ↓
5️⃣ Backend crea DownloadJob + inicia thread
   ↓
6️⃣ Frontend abre SSE stream: /api/progress/{job_id}
   ↓
7️⃣ Backend envía eventos: info → progress → complete
   ↓
8️⃣ Frontend actualiza UI en tiempo real
   ↓
9️⃣ Descarga completada → Movida a historial
```

---

## ⚙️ Configuración

### Variables de entorno (.env)

```env
# Ruta base de descargas
DOWNLOAD_ROOT=/mnt/readynas

# Puerto y host
PORT=5000
HOST=0.0.0.0

# Formatos permitidos
ALLOWED_FORMATS=mp4,webm,mkv,mp3,m4a,wav
DEFAULT_FORMAT=mp4

# Descargas simultáneas máximo
MAX_CONCURRENT_DOWNLOADS=3

# Debug mode (reload en cambios)
DEBUG=false
```

---

## 🔐 Seguridad

⚠️ **Importante**: Esta aplicación NO tiene autenticación

**Recomendaciones para producción:**
- ✅ Usar Nginx como reverse proxy
- ✅ Agregar SSL/TLS (certificado)
- ✅ Limitar acceso por IP/firewall
- ✅ Implementar autenticación
- ✅ No exponer en internet público sin protección

---

## 📚 Documentación Detallada

### Para usuarios
→ [README.md](README.md) - Guía completa de uso

### Para desarrolladores
→ [TECHNICAL.md](TECHNICAL.md) - Arquitectura y diseño
→ [API_EXAMPLES.md](API_EXAMPLES.md) - Ejemplos prácticos

### Inicio rápido
→ [QUICKSTART.md](QUICKSTART.md) - En 2 minutos

---

## 🐛 Troubleshooting

### Error: FFmpeg no encontrado
```bash
# Windows
choco install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Mac
brew install ffmpeg
```

### Puerto 5000 en uso
```bash
# Cambiar en .env
PORT=8000
```

### No se descarga
```bash
# Verificar logs
docker-compose logs -f yt-dlp-downloader

# O localmente:
python main.py
```

---

## 📈 Performance

- **Concurrencia**: Máx 3 descargas (configurable)
- **Memoria**: ~50MB + streaming
- **CPU**: Bajo descarga, alto post-processing
- **SSE**: Ping each 500ms (keep-alive)

---

## 🚀 Deployment

### Local Development
```bash
python main.py
```

### Docker
```bash
docker-compose up -d
```

### Producción (con Nginx + SSL)
```bash
# Ver docker-compose.yml con profile nginx
docker-compose --profile with-nginx up -d
```

---

## 📝 Cambios Recientes

### v1.0.0 (Inicial)
- ✅ Descarga de vídeos/audio
- ✅ Interfaz web responsive
- ✅ SSE progreso en tiempo real
- ✅ Navegador de carpetas
- ✅ Docker + docker-compose
- ✅ API REST completa
- ✅ Documentación completa

---

## 🎯 Roadmap (Próximas mejoras)

- [ ] Autenticación multi-usuario
- [ ] Cola persistente de descargas
- [ ] Integración Jellyfin
- [ ] Dashboard estadísticas
- [ ] Descarga de playlists
- [ ] Subtítulos automáticos
- [ ] Historial permanente (BD)
- [ ] Cancelación de descargas

---

## 📞 Recursos Externos

- 📖 [FastAPI Docs](https://fastapi.tiangolo.com/)
- 🎬 [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- 🐳 [Docker Docs](https://docs.docker.com/)
- 🔄 [Server-Sent Events](https://developer.mozilla.org/es/docs/Web/API/EventSource)

---

## 📄 Licencia

MIT

---

**Versión**: 1.0.0  
**Última actualización**: 2024  
**Estado**: ✅ Producción Ready
