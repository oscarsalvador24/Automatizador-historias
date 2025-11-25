const statusPanel = document.getElementById("status-panel");
const recordingSelect = document.getElementById("recording-select");
const lastRecording = document.getElementById("last-recording");
const excelInfo = document.getElementById("excel-info");
const runFeedback = document.getElementById("run-feedback");

const helpButton = document.getElementById("help-button");
const helpModal = document.getElementById("help-modal");
const closeHelp = document.getElementById("close-help");

const API_HEADERS = { "Content-Type": "application/json" };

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
  recordingSelect.innerHTML = status.available_recordings
    .map((name) => `<option value="${name}">${name}</option>`)
    .join("");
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

helpButton.addEventListener("click", () => helpModal.classList.remove("hidden"));
closeHelp.addEventListener("click", () => helpModal.classList.add("hidden"));
helpModal.addEventListener("click", (event) => {
  if (event.target === helpModal) helpModal.classList.add("hidden");
});

fetchStatus();
