/* =========================================================
   ATIRATH JARVIS — app.js  (CORRECTED BUILD)
   Matched against index.html IDs + style.css classes
========================================================= */

const $ = id => document.getElementById(id);
let token = localStorage.getItem("jarvis_token") || "";
const chatHistory = [];                 // renamed: do NOT shadow window.history

/* ---------- 01. HELPERS ---------- */
function headers() {
  return { "Content-Type": "application/json", "X-JARVIS-Token": token };
}
function showModal() { $("tokenModal").classList.add("show"); }
function hideModal() { $("tokenModal").classList.remove("show"); }

function addMessage(who, text, isError = false) {
  const el = document.createElement("div");
  el.className = "message " + who + (isError ? " error" : "");
  const b = document.createElement("b");
  b.textContent = who === "user" ? "YOU" : "JARVIS";
  const p = document.createElement("p");
  p.textContent = text;
  el.append(b, p);
  $("messages").appendChild(el);
  $("messages").scrollTop = $("messages").scrollHeight;
}

function setReactor(listening) {
  const r = document.querySelector(".reactor");
  if (r) r.classList.toggle("listening", !!listening);   // CSS: .reactor.listening
}

function renderEvents(events) {
  const box = $("events");
  box.innerHTML = "";
  if (!events || !events.length) { box.textContent = "No recent events."; return; }
  events.forEach(ev => {
    const item = document.createElement("div");
    item.className = "event";
    if (typeof ev === "object" && ev !== null) {
      const time = document.createElement("div");
      time.className = "event-time";
      time.textContent = ev.time || ev.timestamp || "";
      const text = document.createElement("div");
      text.textContent = ev.message || ev.text || ev.event || JSON.stringify(ev);
      item.append(time, text);
    } else {
      item.textContent = String(ev);
    }
    box.appendChild(item);
  });
}

/* ---------- 02. API ---------- */
async function api(path, body) {
  const res = await fetch(path, {
    method: body ? "POST" : "GET",
    headers: headers(),
    body: body ? JSON.stringify(body) : undefined
  });
  if (res.status === 401) {
    const err = new Error("Access token required");
    err.status = 401;
    showModal();
    throw err;
  }
  if (!res.ok) {
    const err = new Error((await res.text()) || "Request failed");
    err.status = res.status;
    throw err;
  }
  return res.json();
}

/* ---------- 03. STATUS REFRESH ---------- */
async function refresh() {
  try {
    const d = await api("/api/status");
    $("connection").textContent = "CONNECTED";
    $("aiStatus").textContent = d.ai_configured ? "Online" : "API key missing";
    $("wakeStatus").textContent = d.voice_running ? "Listening" : "Stopped";
    $("platform").textContent = (d.system && d.system.platform) ? d.system.platform : "Windows";
    renderEvents(d.events || []);
    setReactor(d.voice_running);
    return true;
  } catch (e) {
    $("connection").textContent = "OFFLINE";
    if (e.status === 401) showModal();
    return false;
  }
}

/* ---------- 04. CHAT ---------- */
$("chatForm").addEventListener("submit", async e => {
  e.preventDefault();
  const msg = $("prompt").value.trim();
  if (!msg) return;
  $("prompt").value = "";
  addMessage("user", msg);
  chatHistory.push({ role: "user", content: msg });
  try {
    const d = await api("/api/chat", { message: msg, history: chatHistory.slice(-10) });
    addMessage("jarvis", d.reply);
    chatHistory.push({ role: "assistant", content: d.reply });
  } catch (err) {
    addMessage("jarvis", err.message, true);
  }
});

/* ---------- 05. VOICE ---------- */
$("startVoice").onclick = async () => {
  try { const d = await api("/api/voice/start", {}); addMessage("jarvis", d.result); setReactor(true); refresh(); }
  catch (e) { addMessage("jarvis", e.message, true); }
};
$("stopVoice").onclick = async () => {
  try { const d = await api("/api/voice/stop", {}); addMessage("jarvis", d.result); setReactor(false); refresh(); }
  catch (e) { addMessage("jarvis", e.message, true); }
};

/* ---------- 06. SIDEBAR NAV ---------- */
const navButtons = document.querySelectorAll(".nav");
navButtons.forEach(btn => btn.addEventListener("click", () => {
  navButtons.forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
}));
document.querySelector(".nav").addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
$("voiceNav").addEventListener("click", () => {
  document.querySelector(".hero").scrollIntoView({ behavior: "smooth" });
  $("startVoice").click();
});
$("statusNav").addEventListener("click", () => {
  const panels = document.querySelectorAll(".grid .panel");
  if (panels[1]) panels[1].scrollIntoView({ behavior: "smooth" });
  refresh();
});
$("refresh").onclick = refresh;

/* ---------- 07. QUICK ACTIONS ---------- */
document.querySelectorAll("[data-action]").forEach(btn => btn.onclick = async () => {
  try { const d = await api("/api/action", { action: btn.dataset.action }); addMessage("jarvis", d.result); refresh(); }
  catch (e) { addMessage("jarvis", e.message, true); }
});

/* ---------- 08. TOKEN MODAL ---------- */
$("saveToken").onclick = async () => {
  token = $("tokenInput").value.trim();
  localStorage.setItem("jarvis_token", token);
  try {
    await api("/api/status");          // verify token BEFORE closing modal
    hideModal();
    addMessage("jarvis", "Token accepted — connected to JARVIS core.");
  } catch (e) {
    addMessage("jarvis", e.message, true);   // modal stays open
  }
  refresh();
};

/* ---------- 09. COMPUTER TOOLS (PHASE 2) ---------- */
function toolError(msg) {
  const out = $("computerOutput");
  out.classList.remove("good"); out.classList.add("bad");
  out.textContent = msg;
  addMessage("jarvis", msg, true);
}

async function computerRequest(path, body) {
  const out = $("computerOutput");
  try {
    const d = await api(path, body);
    out.classList.remove("bad"); out.classList.add("good");
    let text;
    if (d.result) text = d.result;
    else if (d.content) text = d.content;
    else if (d.results) text = d.results.length
      ? d.results.map(r => typeof r === "object" ? (r.name || r.path || JSON.stringify(r)) : r).join("\n")
      : "No matching files found in the JARVIS workspace.";
    else text = "Completed.";
    out.textContent = text;
    addMessage("jarvis", String(text).slice(0, 2500));
    refresh();
  } catch (e) {
    out.classList.remove("good"); out.classList.add("bad");
    out.textContent = e.message;
    addMessage("jarvis", e.message, true);
  }
}

$("launchApp").onclick   = () => computerRequest("/api/computer/launch", { name: $("appName").value });
$("openWebsite").onclick = () => {
  const url = $("websiteUrl").value.trim();
  if (!url) return toolError("Enter a website URL first.");
  computerRequest("/api/computer/open-website", { url });
};
$("searchFiles").onclick = () => {
  const q = $("fileQuery").value.trim();
  if (!q) return toolError("Type a search keyword first.");
  computerRequest("/api/computer/search-files", { query: q });
};
$("readFile").onclick = () => {
  const p = $("filePath").value.trim();
  if (!p) return toolError("Enter a relative file path first.");
  computerRequest("/api/computer/read-file", { path: p });
};
$("createNote").onclick = () => {
  const n = $("noteName").value.trim();
  if (!n) return toolError("Give the note a filename first.");
  computerRequest("/api/computer/create-note", { filename: n, content: $("noteContent").value });
};
$("typeText").onclick = () => {
  if (!$("typeConfirm").checked) return toolError("Confirm the text and focused destination window first.");
  if (!$("typeContent").value.trim()) return toolError("Nothing to type — enter text first.");
  computerRequest("/api/computer/type-text", { text: $("typeContent").value, confirmed: true });
  $("typeConfirm").checked = false;
};

/* ---------- 10. CSS BRIDGE ----------
   index.html uses some class names that style.css does not define.
   This maps them to the correct CSS classes so the theme renders fully. */
function applyStyleBridges() {
  document.querySelectorAll("button.primary, button.secondary, button.tool-button, button.text-btn, button.send")
    .forEach(b => b.classList.add("btn"));
  document.querySelectorAll(".orb").forEach(o => o.classList.add("brand-logo"));
  document.querySelectorAll(".side-label").forEach(e => e.classList.add("nav-heading"));
  document.querySelectorAll(".side-bottom").forEach(e => e.classList.add("sidebar-bottom"));
  const header = document.querySelector("header"); if (header) header.classList.add("topbar");
  document.querySelectorAll(".dot").forEach(d => d.classList.add("green-dot"));
  $("connection").classList.add("connection");
  $("chatForm").classList.add("chat-form");
  document.querySelectorAll(".panel-head").forEach(h => h.classList.add("panel-heading"));
  document.querySelectorAll(".quick .eyebrow").forEach(t => t.classList.add("quick-title"));
  document.querySelectorAll(".tool-grid > div, .note-maker").forEach(f => f.classList.add("field"));
  document.querySelectorAll(".confirm-line").forEach(c => c.classList.add("checkline"));
  $("computerOutput").classList.add("output");
  $("events").classList.add("event-list");
  const card = document.querySelector(".modal-card"); if (card) card.classList.add("modal-box");
}

/* ---------- 11. BOOT ---------- */
applyStyleBridges();
refresh();
setInterval(refresh, 7000);