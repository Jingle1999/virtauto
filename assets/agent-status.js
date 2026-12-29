/* assets/agent-status.js
   Desktop contract (>=992px):
   - render ONLY a single navigational chip: "Agentic Website" -> /status/
   - NO polling / NO dynamic updates on desktop
   Mobile:
   - keep existing detailed agent strip + polling
*/
"use strict";

/* =========================
   Config
========================= */
const TRUTH_PATH = "/ops/reports/system_status.json";
const REFRESH_MS = 30 * 1000; // 30s

/* =========================
   Tiny helpers
========================= */
const $ = (sel, root = document) => root.querySelector(sel);

const industryDE = document.documentElement.dataset?.industryLocalized === "true";
const labelDE = (en, de) => industryDE ? de : en;

const statusLabels = {ACTIVE:"AKTIV",STABILIZATION:"STABILISIERUNG",GREEN:"GRÜN",YELLOW:"GELB",RED:"ROT",UNKNOWN:"UNBEKANNT",SUPERVISED:"ÜBERWACHT",AUTONOMOUS:"AUTONOM",PLANNED:"GEPLANT",MANUAL:"MANUELL",DEGRADED:"EINGESCHRÄNKT",OPERATIONAL:"BETRIEBSBEREIT"};
const displayStatus = (v, fallback) => industryDE ? (statusLabels[upper(v,fallback)] ?? upper(v,fallback)) : upper(v,fallback);

function isDesktopInitially() {
  // Static-at-load semantics (no resize re-render)
  return window.innerWidth >= 992;
}

function safe(v, fallback = "") {
  return v === undefined || v === null ? fallback : v;
}

function upper(v, fallback = "") {
  return String(safe(v, fallback)).toUpperCase();
}

function fmtPct(v) {
  const n = Number(v);
  if (!Number.isFinite(n)) return null;
  const pct = n <= 1 ? n * 100 : n; // Accept either 0..1 or 0..100
  return `${pct.toFixed(1)}%`;
}

function fmtTs(ts) {
  if (!ts) return null;
  const s = String(ts);
  try {
    const d = new Date(s);
    if (Number.isNaN(d.getTime())) return s;
    const pad = (x) => String(x).padStart(2, "0");
    return (
      `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ` +
      `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
    );
  } catch {
    return s;
  }
}

/* =========================
   Classification
========================= */
function classifySignal(state) {
  const s = upper(state, "");
  if (["ACTIVE", "OK", "GREEN", "ONLINE", "PASS", "OPERATIONAL", "ENFORCED"].some((k) => s.includes(k))) return "ok";
  if (["WARN", "IN_PROGRESS", "UNKNOWN", "SUPERVISED", "MANUAL", "LIMITED"].some((k) => s.includes(k))) return "warn";
  if (["FAIL", "FAILED", "DOWN", "CRITICAL", "ISSUE", "BLOCK"].some((k) => s.includes(k))) return "crit";
  return "warn";
}

function classifyAgentState(state) {
  const s = upper(state, "");
  if (["OPERATIONAL", "ONLINE", "ACTIVE", "OK", "PASS"].some((k) => s.includes(k))) return "ok";
  if (["DEGRADED", "ERROR", "FAIL", "FAILED", "OFFLINE", "DOWN"].some((k) => s.includes(k))) return "crit";
  return "warn";
}

/* =========================
   Agent mapping
========================= */
const AGENTS = [
  { id: "status", label: "Status Agent", aliases: ["status", "status_agent", "monitor", "monitoring", "self_monitoring"] },
  { id: "audit", label: "Audit Agent", aliases: ["audit", "audit_agent", "site_audit", "quality_audit"] },
  { id: "security", label: "Security Agent", aliases: ["security", "security_agent", "guardian", "self_guardian"] },
  { id: "consistency", label: "Consistency Agent", aliases: ["consistency", "consistency_agent", "self_consistency", "self_knowledge"] },
  { id: "content", label: "Content Agent", aliases: ["content", "content_agent", "self_content", "self_creation"] },
  { id: "release", label: "Release Agent", aliases: ["release", "release_agent", "deploy", "deploy_agent"] },
  { id: "sre", label: "Site Reliability", aliases: ["sre", "site_reliability", "reliability", "reliability_agent"] },
];

function resolveAgentKey(agentsObj, aliases) {
  if (!agentsObj) return null;
  const keys = Object.keys(agentsObj);
  const lower = new Map(keys.map((k) => [k.toLowerCase(), k]));
  for (const a of aliases) {
    const hit = lower.get(String(a).toLowerCase());
    if (hit) return hit;
  }
  return null;
}

/* =========================
   DOM targets (defensive)
========================= */
function ensureContainer() {
  // Prefer header container to avoid "rendering into head" mistakes or duplicated IDs.
  const headerContainer = document.querySelector("header #agent-chips");
  if (headerContainer) {
    // If multiple exist, remove non-header duplicates (prevents invisible render).
    const all = Array.from(document.querySelectorAll("#agent-chips"));
    for (const el of all) {
      if (el !== headerContainer) {
        try { el.remove(); } catch (_) {}
      }
    }
    return headerContainer;
  }

  // Fallback: first occurrence (legacy)
  return document.getElementById("agent-chips");
}

/* =========================
   Desktop: single chip
========================= */
function renderDesktopFlag(container) {
  container.innerHTML = `
    <div class="agent-flag">
      <a href="${labelDE("/status/", "status/index-de.html")}" class="agent-link">${labelDE("Agentic Website", "Website mit Agenten")}</a>
    </div>
  `;
}

/* =========================
   Mobile: full strip
========================= */
function renderSkeleton(container) {
  container.innerHTML = `
    <div class="agentic-strip" role="group" aria-label="${labelDE('Agent status strip', 'Agentenzustandsleiste')}">
      <div class="agentic-strip__left" aria-label="${labelDE('System indicators', 'Systemanzeigen')}"></div>
      <div class="agentic-strip__right" aria-label="${labelDE('Agent health', 'Agentenzustand')}"></div>
    </div>
  `;
}

function renderSystemIndicators(container, status) {
  const left = $(".agentic-strip__left", container);
  if (!left) return;

  const generatedAt =
    status?.generated_at || status?.generatedAt || status?.timestamp || status?.generated || null;

  const sysState =
    status?.system?.state || status?.system_state || status?.systemState || status?.state || null;

  const sysMode =
    status?.system?.mode || status?.system_mode || status?.systemMode || status?.mode || null;

  const healthSignal =
    status?.health?.signal || status?.health_signal || status?.healthSignal || null;

  const healthScore =
    status?.health?.overall_score || status?.health?.score || status?.health_overall_score || status?.health_score || null;

  const autonomyObj = status?.autonomy_score || status?.autonomy || null;
  const autonomyPct = autonomyObj?.percent ?? autonomyObj?.pct ?? autonomyObj?.value ?? null;

  const links = status?.links || {};
  const traceAvail = Boolean(links?.decision_trace || links?.decision_trace_json || links?.latest_decision);

  const sysCls = classifySignal(healthSignal || sysState);

  const healthScoreText = fmtPct(healthScore);
  const autonomyText = fmtPct(autonomyPct);
  const updatedText = fmtTs(generatedAt);

  left.innerHTML = `
    <span class="agentic-pill ${sysCls}" title="${labelDE('System state from truth source', 'Systemzustand aus der Referenzquelle')}">
      <span class="dot"></span>
      ${displayStatus(sysState, "ACTIVE")}${sysMode ? ` · ${displayStatus(sysMode)}` : ""}
    </span>

    <span class="agentic-pill ${classifySignal(healthSignal)}" title="${labelDE('Health signal from truth source', 'Zustandssignal aus der Referenzquelle')}">
      <span class="dot"></span>
      ${labelDE("HEALTH", "ZUSTAND")} ${displayStatus(healthSignal, "UNKNOWN")}${healthScoreText ? ` · ${healthScoreText}` : ""}
    </span>

    ${autonomyText ? `
      <span class="agentic-pill ok" title="${labelDE('Confirmed autonomy from truth source (not a claim beyond evidence)', 'Bestätigte Autonomie aus der Referenzquelle')}">
        <span class="dot"></span>
        ${labelDE("AUTONOMY", "AUTONOMIE")} ${autonomyText}
      </span>
    ` : ""}

    <span class="agentic-pill ${traceAvail ? "ok" : "warn"}" title="${labelDE('Governance visibility (evidence links)', 'Nachvollziehbarkeit der Entscheidungsregeln')}">
      <span class="dot"></span>
      ${labelDE("GOVERNANCE", "NACHVOLLZIEHBARKEIT")} ${traceAvail ? labelDE("TRACE-AVAILABLE", "SPUR VERFÜGBAR") : labelDE("LIMITED", "BEGRENZT")}
    </span>

    ${updatedText ? `<span class="agentic-meta" title="${labelDE('Truth source freshness', 'Aktualität der Referenzquelle')}">${labelDE("updated", "aktualisiert")} ${updatedText}</span>` : ""}
  `;
}

function renderAgents(container, status) {
  const right = $(".agentic-strip__right", container);
  if (!right) return;

  const agentObj = status?.agents || status?.agent || status?.agent_status || {};
  const generatedAt =
    status?.generated_at || status?.generatedAt || status?.timestamp || status?.generated || null;

  const items = AGENTS.map((spec) => {
    const key = resolveAgentKey(agentObj, spec.aliases);
    const data = key ? agentObj[key] : null;

    const rawState = data?.state ?? data?.status ?? "UNKNOWN";
    const rawMode = data?.autonomy_mode ?? data?.autonomy ?? data?.mode ?? null;

    const cls = classifyAgentState(rawState);
    const labelState = cls === "ok" ? labelDE("OPERATIONAL","BETRIEBSBEREIT") : cls === "crit" ? labelDE("DEGRADED","EINGESCHRÄNKT") : labelDE("UNKNOWN","UNBEKANNT");

    const titleBits = [
      spec.label,
      `state=${upper(rawState)}`,
      rawMode ? `mode=${upper(rawMode)}` : null,
      `truth=${TRUTH_PATH}`,
      generatedAt ? `updated=${fmtTs(generatedAt)}` : null,
    ].filter(Boolean);

    const title = titleBits.join(" · ");

    return `
      <span class="agent-chip ${cls}" title="${title}">
        <span class="dot"></span>
        <span class="agent-chip__name">${spec.label}</span>
        <span class="agent-chip__state">${labelState}</span>
      </span>
    `;
  }).join("");

  right.innerHTML = items;
}

function render(container, status) {
  if (!container.querySelector(".agentic-strip")) renderSkeleton(container);
  renderSystemIndicators(container, status);
  renderAgents(container, status);
}

function renderDegraded(container, err) {
  const msg = safe(err?.message, "truth unavailable");
  container.innerHTML = `
    <div class="agentic-strip" role="group" aria-label="${labelDE('Agent status strip', 'Agentenzustandsleiste')}">
      <div class="agentic-strip__left" aria-label="${labelDE('System indicators', 'Systemanzeigen')}">
        <span class="agentic-pill warn" title="${labelDE('Truth source not reachable', 'Referenzquelle nicht erreichbar')}">
          <span class="dot"></span>
          ${labelDE("SYSTEM UNKNOWN", "SYSTEMZUSTAND UNBEKANNT")}
        </span>
        <span class="agentic-meta">${safe(msg)}</span>
      </div>
      <div class="agentic-strip__right" aria-label="${labelDE('Agent health', 'Agentenzustand')}">
        <span class="agent-chip warn" title="${safe(msg)}">
          <span class="dot"></span>
          <span class="agent-chip__name">${labelDE("Agent Strip","Agentenzustand")}</span>
          <span class="agent-chip__state">${labelDE("UNKNOWN","UNBEKANNT")}</span>
        </span>
      </div>
    </div>
  `;
}

/* =========================
   Truth fetch + boot
========================= */
async function fetchTruth() {
  const res = await fetch(TRUTH_PATH, { cache: "no-store" });
  if (!res.ok) throw new Error(`Truth source not reachable (${res.status})`);
  const json = await res.json();
  if (!json || typeof json !== "object") throw new Error("Truth source returned invalid JSON");
  return json;
}

async function bootOnce() {
  const container = ensureContainer();
  if (!container) return;

  // Desktop short-circuit (authoritative)
  if (isDesktopInitially()) {
    renderDesktopFlag(container);
    return;
  }

  try {
    const status = await fetchTruth();
    render(container, status);
  } catch (err) {
    // eslint-disable-next-line no-console
    console.error("[agent-status]", err);
    renderDegraded(container, err);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const container = ensureContainer();
  if (!container) return;

  if (isDesktopInitially()) {
    renderDesktopFlag(container);
    return; // no polling on desktop
  }

  bootOnce();
  window.setInterval(bootOnce, REFRESH_MS);
});