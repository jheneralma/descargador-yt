/**
 * yt-dlp Web Downloader - Frontend Script
 */

// Estado global
const state = {
    downloads: new Map(), // jobId -> downloadData
    history: [],
    currentBrowserPath: "",
    selectedBrowserPath: "",
};

// Elementos del DOM
const elements = {
    downloadForm: document.getElementById("downloadForm"),
    urlInput: document.getElementById("urlInput"),
    formatSelect: document.getElementById("formatSelect"),
    pathInput: document.getElementById("pathInput"),
    filenameInput: document.getElementById("filenameInput"),
    downloadBtn: document.getElementById("downloadBtn"),
    browseBtn: document.getElementById("browseBtn"),
    downloadsList: document.getElementById("downloadsList"),
    historyList: document.getElementById("historyList"),
    browserModal: document.getElementById("browserModal"),
    browserPath: document.getElementById("browserPath"),
    browserItems: document.getElementById("browserItems"),
};

/**
 * Inicialización
 */
document.addEventListener("DOMContentLoaded", () => {
    elements.downloadForm.addEventListener("submit", handleDownloadSubmit);
    elements.browseBtn.addEventListener("click", openBrowser);
    loadInitialData();
});

/**
 * Cargar datos iniciales
 */
async function loadInitialData() {
    try {
        const response = await fetch("/api/info");
        const data = await response.json();
        console.log("Aplicación iniciada:", data);
    } catch (error) {
        console.error("Error cargando datos iniciales:", error);
    }
}

/**
 * Manejo del formulario de descarga
 */
async function handleDownloadSubmit(e) {
    e.preventDefault();

    const url = elements.urlInput.value.trim();
    const format = elements.formatSelect.value;
    const outputPath = elements.pathInput.value.trim();
    const filename = elements.filenameInput.value.trim();

    if (!url) {
        alert("Por favor ingresa una URL");
        return;
    }

    // Desabilitar botón durante la solicitud
    elements.downloadBtn.disabled = true;
    elements.downloadBtn.textContent = "Iniciando...";

    try {
        const response = await fetch("/api/download", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                url,
                format,
                output_path: outputPath,
                filename_template: filename || null,
            }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || "Error al iniciar descarga");
        }

        const data = await response.json();
        const jobId = data.job_id;

        // Crear objeto de descarga
        const download = {
            jobId,
            url,
            format,
            title: extractVideoTitle(url),
            status: "descargando",
            progress: 0,
            messages: [],
            startTime: new Date(),
        };

        state.downloads.set(jobId, download);
        addDownloadToUI(download);

        // Limpiar formulario
        elements.downloadForm.reset();
        elements.urlInput.focus();

        // Iniciar stream SSE
        streamProgress(jobId);

    } catch (error) {
        alert(`Error: ${error.message}`);
    } finally {
        elements.downloadBtn.disabled = false;
        elements.downloadBtn.textContent = "Iniciar Descarga";
    }
}

/**
 * Stream de progreso con SSE
 */
function streamProgress(jobId) {
    const eventSource = new EventSource(`/api/progress/${jobId}`);

    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            updateDownloadProgress(jobId, data);
        } catch (error) {
            console.error("Error procesando evento SSE:", error);
        }
    };

    eventSource.onerror = (error) => {
        console.error("Error en stream SSE:", error);
        eventSource.close();
        const download = state.downloads.get(jobId);
        if (download) {
            download.status = "error";
            updateDownloadUI(download);
        }
    };
}

/**
 * Actualizar progreso de descarga
 */
function updateDownloadProgress(jobId, data) {
    const download = state.downloads.get(jobId);
    if (!download) return;

    switch (data.type) {
        case "progress":
            download.progress = parseFloat(data.percent) || 0;
            download.speed = data.speed;
            download.eta = data.eta;
            download.status = "descargando";
            break;

        case "info":
        case "complete":
            download.messages.push(data.message);
            if (data.type === "complete") {
                download.status = "completado";
                state.history.push({ ...download, timestamp: new Date() });
            }
            break;

        case "error":
            download.status = "error";
            download.messages.push(`❌ ${data.message}`);
            break;

        case "done":
            eventSource?.close?.();
            break;
    }

    updateDownloadUI(download);
}

/**
 * Agregar descarga a la UI
 */
function addDownloadToUI(download) {
    const template = document.getElementById("downloadItemTemplate");
    const element = template.content.cloneNode(true);

    // Asignar contenido
    element.querySelector(".download-title").textContent = download.title;
    element.querySelector(".download-url").textContent = download.url;
    element.querySelector(".download-status").textContent = "⏳ Descargando";

    const container = document.createElement("div");
    container.id = `download-${download.jobId}`;
    container.appendChild(element);

    // Si está vacío, reemplazar el estado vacío
    if (elements.downloadsList.querySelector(".empty-state")) {
        elements.downloadsList.innerHTML = "";
    }

    elements.downloadsList.appendChild(container);
}

/**
 * Actualizar UI de descarga
 */
function updateDownloadUI(download) {
    const element = document.getElementById(`download-${download.jobId}`);
    if (!element) return;

    // Estado
    const statusEl = element.querySelector(".download-status");
    const statusEmoji = {
        descargando: "⏳",
        completado: "✅",
        error: "❌",
    }[download.status];
    statusEl.textContent = `${statusEmoji} ${capitalize(download.status)}`;

    // Progreso
    element.querySelector(".progress-fill").style.width = `${download.progress}%`;
    element.querySelector(".progress-text").textContent = `${download.progress}%`;

    // Detalles
    element.querySelector(".download-speed").textContent = `⚡ ${download.speed || "-"}`;
    element.querySelector(".download-eta").textContent = `⏱️ ${download.eta || "-"}`;

    // Mensajes
    const messagesEl = element.querySelector(".download-messages");
    if (download.messages.length > 0) {
        messagesEl.innerHTML = download.messages
            .map((msg) => `<div class="message">${msg}</div>`)
            .join("");
    }
}

/**
 * Navegador de carpetas - Abrir
 */
async function openBrowser() {
    state.selectedBrowserPath = elements.pathInput.value.trim();
    state.currentBrowserPath = state.selectedBrowserPath;
    elements.browserModal.style.display = "block";
    await loadBrowserFolder("");
}

/**
 * Navegador de carpetas - Cerrar
 */
function closeBrowser() {
    elements.browserModal.style.display = "none";
}

/**
 * Cargar carpeta en navegador
 */
async function loadBrowserFolder(path) {
    try {
        elements.browserItems.innerHTML = '<div class="loading">Cargando...</div>';

        const response = await fetch(`/api/browse?path=${encodeURIComponent(path)}`);
        if (!response.ok) throw new Error("Error cargando carpeta");

        const data = await response.json();
        state.currentBrowserPath = data.current_path;
        elements.browserPath.textContent = data.current_path;

        let html = "";

        // Botón de carpeta padre
        if (data.parent_path !== null) {
            html += `<div class="browser-item folder" onclick="loadBrowserFolder('${data.parent_path}')">
                📁 ..
            </div>`;
        }

        // Items
        data.items.forEach((item) => {
            const icon = item.type === "directory" ? "📁" : "📄";
            const onclick = item.type === "directory"
                ? `loadBrowserFolder('${item.path}')`
                : "";

            html += `<div class="browser-item ${item.type}" ${onclick ? `onclick="${onclick}"` : ""}>
                ${icon} ${escapeHtml(item.name)}
            </div>`;
        });

        elements.browserItems.innerHTML = html || '<div class="empty-state">Carpeta vacía</div>';

    } catch (error) {
        elements.browserItems.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

/**
 * Seleccionar ruta en navegador
 */
function selectCurrentPath() {
    elements.pathInput.value = state.currentBrowserPath === "/" ? "" : state.currentBrowserPath;
    closeBrowser();
}

/**
 * Utilidades
 */
function extractVideoTitle(url) {
    try {
        const urlObj = new URL(url);
        const videoId = urlObj.searchParams.get("v");
        return videoId || "Descarga";
    } catch {
        return "Descarga";
    }
}

function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// Cerrar modal al hacer click fuera
window.addEventListener("click", (e) => {
    if (e.target === elements.browserModal) {
        closeBrowser();
    }
});
