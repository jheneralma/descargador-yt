# ⚡ Quick Start - Inicio Rápido

## 🚀 En 2 minutos

### Opción A: Docker (Más fácil)

```bash
cd descargador-yt
cp .env.example .env
docker-compose up -d
```

✅ Listo! Accede a: **http://localhost:5000**

### Opción B: Python Local (con uv)

```bash
cd descargador-yt

# Instalar uv si no lo tienes
pip install uv

# Sincronizar dependencias + crear venv
uv sync

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instalar FFmpeg (si no está)
# Windows: choco install ffmpeg
# Linux: sudo apt-get install ffmpeg
# Mac: brew install ffmpeg

# Ejecutar
python main.py
```

✅ Listo! Accede a: **http://localhost:5000**

---

## 📋 Primeros pasos

1. **Pega una URL de YouTube**
   ```
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   ```

2. **Elige formato** (MP4, MP3, etc)

3. **Presiona "Iniciar Descarga"**

4. **Observa el progreso en tiempo real** ⏳

5. **¡Descargado!** ✅

---

## 🎯 Casos de uso comunes

### Descargar MP3
```
URL: https://www.youtube.com/watch?v=...
Formato: MP3
Carpeta: Música
```

### Descargar película HD
```
URL: https://www.youtube.com/watch?v=...
Formato: MP4
Carpeta: Películas
```

### Descargar en NAS
```
1. Montar NAS: /mnt/nas
2. Editar .env: DOWNLOAD_ROOT=/mnt/nas
3. Carpeta: Películas/Jellyfin
```

---

## 🐛 Problemas comunes

### Error: "FFmpeg no encontrado"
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

### Carpeta vacía en navegador
- Verificar permisos: `chmod 755 /path`
- Usar ruta absoluta en DOWNLOAD_ROOT

---

## 📚 Documentación completa

- [README.md](README.md) - Documentación completa
- [TECHNICAL.md](TECHNICAL.md) - Guía técnica
- [http://localhost:5000/docs](http://localhost:5000/docs) - API Swagger (cuando está ejecutando)

---

## 💡 Tips

- Usa el navegador de carpetas (botón "Explorar")
- Deja el navegador abierto para ver progreso en tiempo real
- Los trabajos se limpian automáticamente después de completarse
- Accede a `/docs` para probar la API

¡Disfruta! 🎬📥
