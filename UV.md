# 📦 UV - Gestor de Paquetes Moderno

Este proyecto usa **uv** como gestor de dependencias. uv es una herramienta moderna, rápida y confiable para gestionar entornos virtuales de Python.

## ¿Por qué uv?

- ✅ **50-100x más rápido** que pip/virtualenv
- ✅ Reemplaza pip, virtualenv y venv
- ✅ Manejo de lockfile automático (`uv.lock`)
- ✅ Instalación única de todas las herramientas
- ✅ Compatible con `pyproject.toml` estándar

## 🚀 Instalación

### Opción 1: Instalador oficial (Recomendado)

**Windows, Linux, macOS**:
```bash
curl https://astral.sh/uv/install.sh | sh
```

O descarga desde: https://github.com/astral-sh/uv/releases

### Opción 2: Con pip

```bash
pip install uv
```

### Opción 3: Con Homebrew (macOS)

```bash
brew install uv
```

### Verificar instalación

```bash
uv --version
```

---

## 📖 Comandos Principales

### Crear entorno virtual e instalar dependencias

```bash
uv sync
```

Este comando:
- ✅ Crea `.venv/` automáticamente
- ✅ Lee `pyproject.toml`
- ✅ Instala todas las dependencias
- ✅ Crea `uv.lock` (lockfile reproducible)

### Activar entorno virtual

**Windows**:
```bash
.venv\Scripts\activate
```

**Linux/macOS**:
```bash
source .venv/bin/activate
```

### Ejecutar scripts sin activar

```bash
# Sin necesidad de activar .venv
uv run python main.py
uv run uvicorn app.main:app --reload
```

### Añadir dependencias

```bash
uv add fastapi
uv add yt-dlp@latest
```

### Añadir dependencias de desarrollo

```bash
uv add --dev pytest
uv add --dev pytest-asyncio
```

### Actualizar dependencias

```bash
# Actualizar todo
uv sync --upgrade

# Actualizar un paquete específico
uv add --upgrade fastapi
```

### Remover dependencias

```bash
uv remove fastapi
```

### Ver dependencias instaladas

```bash
uv pip list
```

---

## 📋 Estructura de pyproject.toml

```toml
[project]
name = "descargador-yt"
version = "1.0.0"
requires-python = ">=3.12"

dependencies = [
    "fastapi>=0.104.1",
    "uvicorn[standard]>=0.24.0",
    # ... más dependencias
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio>=0.21.0",
]

[tool.uv]
dev-dependencies = [
    "pytest>=7.0",
    "pytest-asyncio>=0.21.0",
]
```

---

## 🔄 Flujo de Trabajo

### Primera vez

```bash
# 1. Clonar/descargar proyecto
cd descargador-yt

# 2. Instalar uv (si no lo tienes)
pip install uv

# 3. Sincronizar entorno
uv sync

# 4. Activar
source .venv/bin/activate  # Linux/macOS
# o .venv\Scripts\activate  # Windows

# 5. Ejecutar
python main.py
```

### Desarrollo diario

```bash
# Activar entorno (si no estaba activado)
source .venv/bin/activate

# Ejecutar proyecto con reload
uvicorn app.main:app --reload

# O simplemente:
python main.py
```

### Agregar nueva dependencia

```bash
uv add nueva-libreria
# Se actualiza automáticamente:
# - pyproject.toml (dependencies)
# - uv.lock (reproducible)
```

---

## 🐳 Con Docker

El archivo `Dockerfile` incluye uv:

```dockerfile
RUN pip install --upgrade pip uv && \
    uv pip install --system -e .
```

---

## 📝 uv.lock

Este archivo se genera automáticamente y **debe ser commiteado** a git:

```bash
git add uv.lock
git commit -m "Update dependencies"
```

Garantiza que todos (y CI/CD) usen exactamente las mismas versiones.

---

## 🆘 Troubleshooting

### uv no se encuentra

```bash
# Asegúrate que esté en PATH
which uv  # Linux/macOS
where uv  # Windows

# Reinstala
pip install --upgrade uv
```

### Entorno corrupto

```bash
# Limpiar y recrear
rm -rf .venv uv.lock
uv sync
```

### Conflictos de versiones

```bash
# Mostrar árbol de dependencias
uv pip compile requirements-in.txt

# O usar:
uv sync --upgrade
```

---

## 📚 Más información

- 📖 [Documentación oficial uv](https://docs.astral.sh/uv/)
- 🔗 [GitHub: astral-sh/uv](https://github.com/astral-sh/uv)
- 💬 [Comparativa con pip/poetry](https://docs.astral.sh/uv/guides/comparison/)

---

**Versión de uv recomendada**: 0.1.8+
