# Ejemplos de uso de la API

## 🔧 Requisitos previos

```bash
# Asegúrate que el servidor está corriendo:
# http://localhost:5000
```

---

## 📡 Ejemplos con CURL

### 1. Obtener información de la aplicación

```bash
curl http://localhost:5000/api/info
```

**Respuesta:**
```json
{
  "name": "yt-dlp Web Downloader",
  "version": "1.0.0",
  "allowed_formats": ["mp4", "webm", "mkv", "mp3", "m4a", "wav"],
  "default_format": "mp4",
  "download_root": "/mnt/readynas"
}
```

### 2. Obtener formatos permitidos

```bash
curl http://localhost:5000/api/formats
```

**Respuesta:**
```json
{
  "allowed_formats": ["mp4", "webm", "mkv", "mp3", "m4a", "wav"],
  "default_format": "mp4",
  "max_concurrent_downloads": 3
}
```

### 3. Iniciar descarga (POST)

```bash
curl -X POST http://localhost:5000/api/download \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "format": "mp4",
    "output_path": "Películas",
    "filename_template": "video-descargado"
  }'
```

**Respuesta:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Descarga iniciada. Job ID: 550e8400-e29b-41d4-a716-446655440000"
}
```

### 4. Obtener estado de descarga

```bash
curl http://localhost:5000/api/status/550e8400-e29b-41d4-a716-446655440000
```

**Respuesta:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "descargando",
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

### 5. SSE Stream de progreso

```bash
# En una terminal, abre stream de eventos:
curl -N http://localhost:5000/api/progress/550e8400-e29b-41d4-a716-446655440000
```

**Eventos (one per line):**
```
data: {"type":"info","message":"Iniciando descarga: https://www.youtube.com/watch?v=...","timestamp":"2024-01-15T10:30:45.123456"}

data: {"type":"progress","status":"downloading","percent":"25%","speed":"1.2 MB/s","eta":"2m 30s","downloaded":52428800,"total":209715200,"timestamp":"2024-01-15T10:30:48.123456"}

data: {"type":"progress","status":"downloading","percent":"50%","speed":"1.5 MB/s","eta":"1m 45s","downloaded":104857600,"total":209715200,"timestamp":"2024-01-15T10:30:50.123456"}

data: {"type":"info","message":"Descarga completada: video-descargado.mp4","timestamp":"2024-01-15T10:31:02.123456"}

data: {"type":"complete","message":"Descarga completada exitosamente","timestamp":"2024-01-15T10:31:02.123456"}

data: {"type":"done"}
```

### 6. Navegar carpetas

```bash
# Listar raíz de descargas
curl http://localhost:5000/api/browse

# Listar subcarpeta
curl http://localhost:5000/api/browse?path=Películas

# Listar anidada
curl http://localhost:5000/api/browse?path=Películas/Acción
```

**Respuesta:**
```json
{
  "current_path": "/",
  "parent_path": null,
  "items": [
    {
      "name": "Películas",
      "path": "Películas",
      "type": "directory",
      "is_dir": true
    },
    {
      "name": "Música",
      "path": "Música",
      "type": "directory",
      "is_dir": true
    },
    {
      "name": "documento.txt",
      "path": "documento.txt",
      "type": "file",
      "size": 1024,
      "is_dir": false
    }
  ]
}
```

### 7. Información de ruta específica

```bash
curl http://localhost:5000/api/browse/path-info?path=Películas
```

**Respuesta:**
```json
{
  "path": "Películas",
  "full_path": "/mnt/readynas/Películas",
  "is_directory": true,
  "exists": true
}
```

### 8. Health check

```bash
curl http://localhost:5000/health
```

**Respuesta:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "download_root": "/mnt/readynas",
  "max_concurrent_downloads": 3
}
```

---

## 🐍 Ejemplos con Python

### Script: Descargar y monitorear progreso

```python
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

# 1. Iniciar descarga
print("📥 Iniciando descarga...")
response = requests.post(f"{BASE_URL}/api/download", json={
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "format": "mp4",
    "output_path": "Películas",
    "filename_template": "rick-roll"
})

if response.status_code != 200:
    print(f"❌ Error: {response.json()}")
    exit(1)

job_id = response.json()["job_id"]
print(f"✅ Job iniciado: {job_id}")

# 2. Monitorear progreso con SSE
print("\n📊 Monitoreando progreso...\n")

response = requests.get(
    f"{BASE_URL}/api/progress/{job_id}",
    stream=True,
    headers={"Accept": "text/event-stream"}
)

for line in response.iter_lines():
    if line:
        line_str = line.decode('utf-8')
        if line_str.startswith('data: '):
            event_data = json.loads(line_str[6:])
            
            if event_data.get("type") == "progress":
                print(f"  {event_data['percent']:>4s} | "
                      f"⚡ {event_data['speed']:>10s} | "
                      f"⏱️  {event_data['eta']:>10s}")
            
            elif event_data.get("type") == "info":
                print(f"  ℹ️  {event_data['message']}")
            
            elif event_data.get("type") == "complete":
                print(f"  ✅ {event_data['message']}")
            
            elif event_data.get("type") == "error":
                print(f"  ❌ {event_data['message']}")
            
            elif event_data.get("type") == "done":
                print("\n✨ Descarga completada!")
                break
```

### Script: Listar carpetas recursivamente

```python
import requests

BASE_URL = "http://localhost:5000"

def list_folder(path="", indent=0):
    """Lista carpeta recursivamente"""
    response = requests.get(f"{BASE_URL}/api/browse", params={"path": path})
    data = response.json()
    
    for item in data["items"]:
        icon = "📁" if item["is_dir"] else "📄"
        name = item["name"]
        
        if item["is_dir"]:
            print(f"{'  ' * indent}{icon} {name}/")
            # Recursivo
            list_folder(item["path"], indent + 1)
        else:
            size = item.get("size", 0)
            size_mb = size / (1024*1024)
            print(f"{'  ' * indent}{icon} {name} ({size_mb:.2f} MB)")

print("📂 Estructura de descargas:\n")
list_folder()
```

### Script: Batch download (múltiples URLs)

```python
import requests
import time

BASE_URL = "http://localhost:5000"

urls = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
    "https://www.youtube.com/watch?v=9bZkp7q19f0",
]

jobs = []

# Iniciar todas las descargas
print("🚀 Iniciando descargas en lote...\n")
for i, url in enumerate(urls, 1):
    response = requests.post(f"{BASE_URL}/api/download", json={
        "url": url,
        "format": "mp4",
        "output_path": f"Películas/Lote{i}",
    })
    
    if response.status_code == 200:
        job_id = response.json()["job_id"]
        jobs.append(job_id)
        print(f"✅ {i}. Job: {job_id}")
    else:
        print(f"❌ {i}. Error: {response.json()}")

# Monitorear todas
print("\n📊 Monitoreando...\n")
while jobs:
    for job_id in jobs[:]:
        status = requests.get(f"{BASE_URL}/api/status/{job_id}").json()
        
        if status["status"] in ["completed", "error"]:
            print(f"✅ {job_id}: {status['status']}")
            jobs.remove(job_id)
    
    if jobs:
        time.sleep(5)  # Esperar 5 segundos antes de revisar
```

---

## 🔗 Enlaces útiles

- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc
- **Health Check**: http://localhost:5000/health

---

## 💡 Tips

- Las SSE streams no usan polling, son push en tiempo real
- Los job_id son UUIDs válidos durante la sesión
- Los eventos se envían línea por línea (streaming)
- Content-Type: application/json para POST
- Content-Type: text/event-stream para SSE

Enjoy! 🚀
