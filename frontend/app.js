const statusPanel = document.getElementById("status-panel");
const recordingSelect = document.getElementById("recording-select");
const editRecordingSelect = document.getElementById("edit-recording-select");
const lastRecording = document.getElementById("last-recording");
const excelInfo = document.getElementById("excel-info");
const runFeedback = document.getElementById("run-feedback");

const helpButton = document.getElementById("help-button");
const helpModal = document.getElementById("help-modal");
const closeHelp = document.getElementById("close-help");

const actionsContainer = document.getElementById("actions-container");
const actionsList = document.getElementById("actions-list");
const actionsCount = document.getElementById("actions-count");

const API_HEADERS = { "Content-Type": "application/json" };

let currentRecordingData = null;

async function fetchStatus() {
  const res = await fetch("/api/status");
  if (!res.ok) {
    statusPanel.innerHTML = `<p class="error">Error al consultar el estado.</p>`;
    return;
  }
  const data = await res.json();
  renderStatus(data);
}

function renderStatus(status) {
  statusPanel.innerHTML = `
    <p><strong>Grabando:</strong> ${status.recording_active ? "Sí" : "No"}</p>
    <p><strong>Excel cargado:</strong> ${status.excel_loaded ? "Sí" : "No"}</p>
    <p><strong>Grabaciones:</strong> ${status.available_recordings.join(", ") || "—"}</p>
  `;
  
  // Actualizar ambos selects
  const options = status.available_recordings
    .map((name) => `<option value="${name}">${name}</option>`)
    .join("");
  recordingSelect.innerHTML = options;
  editRecordingSelect.innerHTML = options;
}

document.getElementById("refresh-status").addEventListener("click", fetchStatus);

document.getElementById("start-recording").addEventListener("click", async () => {
  const name = document.getElementById("recording-name").value.trim();
  const res = await fetch("/api/recordings/start", {
    method: "POST",
    headers: API_HEADERS,
    body: JSON.stringify({ name: name || null }),
  });
  const data = await res.json();
  alert(data.detail || data.message);
  fetchStatus();
});

document.getElementById("stop-recording").addEventListener("click", async () => {
  const res = await fetch("/api/recordings/stop", { method: "POST" });
  const data = await res.json();
  if (!res.ok) {
    alert(data.detail);
    return;
  }
  lastRecording.textContent = JSON.stringify(data.recording, null, 2);
  alert(data.message);
  fetchStatus();
});

document.getElementById("excel-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById("excel-file");
  if (!fileInput.files.length) return;
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  const res = await fetch("/api/excel/upload", {
    method: "POST",
    body: formData,
  });
  const data = await res.json();
  if (!res.ok) {
    excelInfo.textContent = data.detail;
    return;
  }
  excelInfo.textContent = data.message;
  fetchStatus();
});

document.getElementById("run-automation").addEventListener("click", async () => {
  const recordingName = recordingSelect.value;
  if (!recordingName) {
    alert("No hay ninguna grabación seleccionada.");
    return;
  }
  const limit = document.getElementById("limit-input").value;
  const res = await fetch("/api/automation/run", {
    method: "POST",
    headers: API_HEADERS,
    body: JSON.stringify({ recording_name: recordingName, limit: limit ? Number(limit) : null }),
  });
  const data = await res.json();
  runFeedback.textContent = data.detail || data.message;
});

document.getElementById("stop-automation").addEventListener("click", async () => {
  const res = await fetch("/api/automation/stop", { method: "POST" });
  const data = await res.json();
  runFeedback.textContent = data.detail || data.message;
  if (res.ok) {
    alert("Bucle detenido correctamente");
  }
});

document.getElementById("load-recording-btn").addEventListener("click", async () => {
  const recordingName = editRecordingSelect.value;
  if (!recordingName) {
    alert("Selecciona una grabación primero");
    return;
  }
  
  const res = await fetch(`/api/recordings/${recordingName}`);
  if (!res.ok) {
    alert("Error cargando grabación");
    return;
  }
  
  currentRecordingData = await res.json();
  renderActions(currentRecordingData);
  actionsContainer.classList.remove("hidden");
});

function renderActions(recording) {
  actionsCount.textContent = recording.actions.length;
  actionsList.innerHTML = "";
  
  recording.actions.forEach((action, index) => {
    const actionDiv = document.createElement("div");
    actionDiv.className = "action-item";
    
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.id = `action-${index}`;
    checkbox.dataset.index = index;
    checkbox.dataset.actionId = action.id;
    
    const label = document.createElement("label");
    label.htmlFor = `action-${index}`;
    label.textContent = formatAction(action, index);
    
    const addDelayBtn = document.createElement("button");
    addDelayBtn.textContent = "➕ Delay";
    addDelayBtn.className = "small-button";
    addDelayBtn.dataset.index = index;
    addDelayBtn.title = "Añadir delay después de esta acción";
    addDelayBtn.addEventListener("click", () => insertDelayAfter(index));
    
    actionDiv.appendChild(checkbox);
    actionDiv.appendChild(label);
    actionDiv.appendChild(addDelayBtn);
    actionsList.appendChild(actionDiv);
  });
}

async function insertDelayAfter(index) {
  const seconds = prompt("¿Cuántos segundos de espera? (ej: 1.5)", "1.0");
  if (seconds === null) return;
  
  const delaySeconds = parseFloat(seconds);
  if (isNaN(delaySeconds) || delaySeconds < 0) {
    alert("Por favor, introduce un número válido >= 0");
    return;
  }
  
  const recordingName = editRecordingSelect.value;
  const insertIndex = index + 1; // Insertar después de la acción actual
  
  const res = await fetch(`/api/recordings/${recordingName}/insert-delay`, {
    method: "POST",
    headers: API_HEADERS,
    body: JSON.stringify({
      recording_name: recordingName,
      index: insertIndex,
      seconds: delaySeconds
    }),
  });
  
  const data = await res.json();
  if (res.ok) {
    alert(data.message);
    // Recargar las acciones
    document.getElementById("load-recording-btn").click();
  } else {
    alert("Error: " + data.detail);
  }
}

function formatAction(action, index) {
  const type = action.type;
  const payload = action.payload;
  
  switch(type) {
    case "mouse_move":
      return `${index + 1}. Mover ratón a (${payload.x}, ${payload.y})`;
    case "mouse_click":
      if (payload.button === "scroll") {
        return `${index + 1}. Scroll (${payload.dy > 0 ? 'arriba' : 'abajo'})`;
      }
      return `${index + 1}. Click ${payload.button} en (${payload.x}, ${payload.y})`;
    case "keyboard":
      if (payload.combination) {
        return `${index + 1}. ${payload.combination}`;
      } else if (payload.modifiers && payload.modifiers.length > 0) {
        return `${index + 1}. ${payload.modifiers.join("+")}+${payload.key}`;
      } else {
        return `${index + 1}. Tecla: ${payload.key || "?"}`;
      }
    case "delay":
      return `${index + 1}. Espera ${payload.seconds}s`;
    case "clipboard":
      return `${index + 1}. Pegar texto: "${payload.text.substring(0, 30)}..."`;
    default:
      return `${index + 1}. ${type}`;
  }
}

document.getElementById("delete-selected-actions").addEventListener("click", async () => {
  const checkboxes = actionsList.querySelectorAll('input[type="checkbox"]:checked');
  if (checkboxes.length === 0) {
    alert("Selecciona al menos una acción para eliminar");
    return;
  }
  
  const indices = Array.from(checkboxes).map(cb => parseInt(cb.dataset.index));
  const recordingName = editRecordingSelect.value;
  
  const confirmed = confirm(`¿Eliminar ${indices.length} acción(es)?`);
  if (!confirmed) return;
  
  const res = await fetch(`/api/recordings/${recordingName}/delete-actions`, {
    method: "POST",
    headers: API_HEADERS,
    body: JSON.stringify({ recording_name: recordingName, indices }),
  });
  
  const data = await res.json();
  if (res.ok) {
    alert(data.message);
    // Recargar las acciones
    document.getElementById("load-recording-btn").click();
  } else {
    alert("Error: " + data.detail);
  }
});

helpButton.addEventListener("click", () => helpModal.classList.remove("hidden"));
closeHelp.addEventListener("click", () => helpModal.classList.add("hidden"));
helpModal.addEventListener("click", (event) => {
  if (event.target === helpModal) helpModal.classList.add("hidden");
});

fetchStatus();
