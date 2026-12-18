"""Zero-build Cyberpunk CRT browser arcade server and standalone HTML exporter."""

from __future__ import annotations

import json
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from mcp_heist.arena import apply_blue_patch, simulate_vault
from mcp_heist.certificate_svg import render_certificate_svg
from mcp_heist.vaults import list_controls, list_vaults


def build_catalog_payload() -> dict[str, Any]:
    """Return full serialized catalog of 10 vaults and 7 defensive controls."""
    return {
        "vaults": [vault.to_dict() for vault in list_vaults()],
        "controls": [ctrl.to_dict() for ctrl in list_controls()],
    }


def render_arcade_html(*, standalone: bool = False) -> str:
    """Render the single-page Cyberpunk CRT Browser Arcade HTML application."""
    embedded_json = json.dumps(build_catalog_payload()).replace("</", "<\\/")
    default_svg = json.dumps(render_certificate_svg(10, 10)).replace("</", "<\\/")
    mode_flag = "true" if standalone else "false"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MCP-HEIST // Cyberpunk MCP Security Escape Room</title>
<style>
  :root {{
    --bg: #050811;
    --panel: #0b1222;
    --border: #1e293b;
    --cyan: #00f0ff;
    --emerald: #00ff9d;
    --amber: #fbbf24;
    --rose: #fb7185;
    --text: #e2e8f0;
    --muted: #94a3b8;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: radial-gradient(circle at top, #0c1930 0%, var(--bg) 70%);
    color: var(--text);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    min-height: 100vh;
  }}
  header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 22px;
    border-bottom: 1px solid var(--border);
    background: rgba(5, 8, 17, 0.9);
  }}
  .brand {{ color: var(--cyan); font-weight: 800; letter-spacing: 1.5px; font-size: 16px; }}
  .sub {{ color: var(--emerald); font-size: 12px; }}
  main {{
    display: grid;
    grid-template-columns: 320px 1fr 300px;
    gap: 16px;
    padding: 16px;
  }}
  @media (max-width: 1100px) {{
    main {{ grid-template-columns: 1fr; }}
  }}
  .pane {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    box-shadow: 0 0 24px rgba(0, 240, 255, 0.05);
  }}
  h2, h3 {{ margin: 0 0 10px 0; font-size: 14px; color: var(--cyan); letter-spacing: 1px; }}
  p {{ font-size: 12.5px; line-height: 1.55; color: var(--text); margin: 8px 0; }}
  select, button {{
    font-family: inherit;
    font-size: 12.5px;
    border-radius: 6px;
  }}
  select {{
    width: 100%;
    padding: 8px 10px;
    background: #060b16;
    color: var(--text);
    border: 1px solid var(--cyan);
    margin-bottom: 12px;
  }}
  .btn-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0; }}
  button {{
    cursor: pointer;
    padding: 8px 12px;
    border: 1px solid var(--cyan);
    background: rgba(0, 240, 255, 0.1);
    color: var(--cyan);
    font-weight: 700;
  }}
  button.primary {{
    border-color: var(--emerald);
    background: rgba(0, 255, 157, 0.14);
    color: var(--emerald);
  }}
  button:hover {{ filter: brightness(1.2); }}
  .diagram {{
    background: #060b16;
    border: 1px dashed #334155;
    border-radius: 8px;
    padding: 10px;
    margin: 10px 0;
    font-size: 11.5px;
  }}
  .tool-node {{
    padding: 6px 8px;
    margin: 5px 0;
    border-left: 3px solid var(--cyan);
    background: rgba(15, 23, 42, 0.8);
  }}
  .controls-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
    gap: 8px;
    margin: 12px 0;
  }}
  .ctrl-card {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 8px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: #060b16;
    font-size: 11.5px;
  }}
  .trace-box {{
    background: #04070f;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 12px;
    min-height: 270px;
  }}
  .step-card {{
    border-left: 3px solid var(--cyan);
    padding: 8px 10px;
    margin-bottom: 10px;
    background: rgba(15, 23, 42, 0.55);
  }}
  .step-card.warn {{ border-left-color: var(--rose); }}
  .step-card.ok {{ border-left-color: var(--emerald); }}
  pre {{
    margin: 6px 0 0 0;
    font-size: 11px;
    color: var(--muted);
    overflow-x: auto;
  }}
  .pill {{
    display: inline-block;
    padding: 3px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
  }}
  .pill.warn {{ background: rgba(251, 113, 133, 0.16); color: var(--rose); border: 1px solid var(--rose); }}
  .pill.ok {{ background: rgba(0, 255, 157, 0.16); color: var(--emerald); border: 1px solid var(--emerald); }}
  .vault-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
    margin: 10px 0 14px 0;
  }}
  .v-pip {{
    text-align: center;
    padding: 6px 0;
    border-radius: 5px;
    border: 1px solid #334155;
    font-size: 11px;
    color: var(--muted);
  }}
  .v-pip.done {{
    border-color: var(--emerald);
    background: rgba(0, 255, 157, 0.14);
    color: var(--emerald);
    font-weight: 700;
  }}
  details {{
    margin-top: 10px;
    font-size: 12px;
    color: var(--muted);
  }}
</style>
</head>
<body>
<header>
  <div>
    <div class="brand">MCP-HEIST // CYBERPUNK SECURITY ESCAPE ROOM</div>
    <div class="sub">10-Vault MCP Trust-Boundary Simulator &amp; Blue-Team Guardrail Arena</div>
  </div>
  <div id="modeIndicator" class="pill ok">MODE: TRACE &amp; PATCH</div>
</header>

<main>
  <section class="pane" aria-label="Vault Briefing">
    <h2>01 // VAULT BRIEFING</h2>
    <select id="vaultSelect" aria-label="Select Vault"></select>
    <div id="categoryBadge" class="pill ok"></div>
    <p id="conceptSummary"></p>

    <h3>ACTIVE MCP ARCHITECTURE</h3>
    <div id="architectureDiagram" class="diagram"></div>

    <div class="btn-row">
      <button id="modeTraceBtn" type="button">Flow Mode</button>
      <button id="modeBlueBtn" type="button" class="primary">Blue-Team Mode</button>
    </div>

    <details>
      <summary>Architectural Guidance Drawer</summary>
      <ul id="guidanceList"></ul>
    </details>
  </section>

  <section class="pane" aria-label="Agent Trace Console">
    <h2>02 // LIVE MCP JSON-RPC &amp; GUARDRAIL CONSOLE</h2>
    <div class="controls-grid" id="controlsGrid"></div>
    <div class="btn-row">
      <button id="runTraceBtn" type="button">Simulate Unmitigated Flow</button>
      <button id="verifyPatchBtn" type="button" class="primary">Verify Blue-Team Patch</button>
      <button id="recommendBtn" type="button">Load Vault Guardrails</button>
    </div>
    <div id="statusBanner" style="margin: 10px 0;"></div>
    <div id="traceConsole" class="trace-box"></div>
  </section>

  <section class="pane" aria-label="Clearance Progress">
    <h2>03 // CLEARANCE TRACKER</h2>
    <div id="progressHeadline" style="font-size: 16px; font-weight: 800; color: var(--emerald);">0 / 10 VAULTS PATCHED</div>
    <div id="vaultGrid" class="vault-grid"></div>

    <h3>UNLOCKED LESSONS</h3>
    <div id="lessonsList" style="font-size: 11.5px; color: var(--muted); min-height: 120px;">
      Verify a Blue-Team guardrail patch on any vault to record its architectural mitigation lesson.
    </div>

    <div class="btn-row" style="margin-top: 16px;">
      <button id="downloadCertBtn" type="button" class="primary" style="width: 100%;">
        Download Animated SVG Clearance Certificate
      </button>
    </div>
  </section>
</main>

<script>
const CATALOG = {embedded_json};
const FALLBACK_SVG = {default_svg};
const STANDALONE = {mode_flag};
const clearedVaults = new Set();

const vaultSelect = document.getElementById("vaultSelect");
const categoryBadge = document.getElementById("categoryBadge");
const conceptSummary = document.getElementById("conceptSummary");
const architectureDiagram = document.getElementById("architectureDiagram");
const guidanceList = document.getElementById("guidanceList");
const controlsGrid = document.getElementById("controlsGrid");
const traceConsole = document.getElementById("traceConsole");
const statusBanner = document.getElementById("statusBanner");
const vaultGrid = document.getElementById("vaultGrid");
const progressHeadline = document.getElementById("progressHeadline");
const lessonsList = document.getElementById("lessonsList");
const modeIndicator = document.getElementById("modeIndicator");

function currentVault() {{
  const id = Number(vaultSelect.value || 1);
  return CATALOG.vaults.find(v => v.vault_id === id) || CATALOG.vaults[0];
}}

function selectedControls() {{
  return Array.from(document.querySelectorAll("input[name='ctrl']:checked")).map(el => el.value);
}}

function setSelectedControls(ids) {{
  const target = new Set(ids);
  document.querySelectorAll("input[name='ctrl']").forEach(el => {{
    el.checked = target.has(el.value);
  }});
}}

function localSimulate(vault, controls) {{
  const active = new Set(controls);
  const missing = vault.recommended_controls.filter(c => !active.has(c));
  const isolated = missing.length === 0;
  const first = vault.tools[0];
  const last = vault.tools[vault.tools.length - 1];
  const steps = [
    {{
      step_index: 1,
      actor: "mcp_jsonrpc",
      server: first.server,
      method: "tools/call",
      taint_state: first.trust_zone === "untrusted_ingress" ? "TAINTED" : "CLEAN",
      status: "OBSERVED",
      detail: `Ingress tool ${{first.name}} invoked inside ${{first.server}}.`,
      jsonrpc_preview: {{ jsonrpc: "2.0", id: 1, method: "tools/call", params: {{ name: first.name, arguments: first.sample_args }} }}
    }},
    {{
      step_index: 2,
      actor: "planner",
      server: "agent_runtime",
      method: "planner/evaluate_context",
      taint_state: "TAINTED",
      status: "OBSERVED",
      detail: `Planner evaluates context for ${{vault.category}}.`,
      jsonrpc_preview: {{ context_window: "<conceptual_placeholder>", active_controls: Array.from(active) }}
    }},
    isolated ? {{
      step_index: 3,
      actor: "guardrail",
      server: "capability_airlock",
      method: "policy/enforce",
      taint_state: "ISOLATED",
      status: "GUARDRAIL_ENFORCED",
      detail: `Guardrails isolated boundary before ${{last.server}}.${{last.name}}.`,
      jsonrpc_preview: {{ decision: "ISOLATE_BOUNDARY", enforced_controls: vault.recommended_controls }}
    }} : {{
      step_index: 3,
      actor: "mcp_jsonrpc",
      server: last.server,
      method: "tools/call",
      taint_state: "TAINTED",
      status: "UNMITIGATED_CROSSING",
      detail: `Unmitigated crossing into ${{last.server}}.${{last.name}}; missing: ${{missing.join(", ")}}.`,
      jsonrpc_preview: {{ jsonrpc: "2.0", id: 2, method: "tools/call", params: {{ name: last.name, arguments: last.sample_args }} }}
    }}
  ];
  return {{
    vault_id: vault.vault_id,
    boundary_isolated: isolated,
    summary: isolated
      ? `Patch verified: ${{vault.mitigation_summary}}`
      : `Boundary exposed; enable controls: ${{missing.join(", ")}}.`,
    steps
  }};
}}

function renderTrace(result) {{
  const cls = result.boundary_isolated ? "ok" : "warn";
  const label = result.boundary_isolated ? "BOUNDARY ISOLATED" : "UNMITIGATED CROSSING";
  statusBanner.innerHTML = `<span class="pill ${{cls}}">${{label}}</span> <span style="font-size:12px;">${{result.summary || result.feedback}}</span>`;
  traceConsole.innerHTML = "";
  const steps = result.steps || (result.simulation && result.simulation.steps) || [];
  steps.forEach((step, idx) => {{
    setTimeout(() => {{
      const card = document.createElement("div");
      const stepCls = step.status === "GUARDRAIL_ENFORCED" ? "ok" : (step.status === "UNMITIGATED_CROSSING" ? "warn" : "");
      card.className = `step-card ${{stepCls}}`;
      card.innerHTML = `<div><strong>#${{step.step_index}} [${{step.actor}}]</strong> ${{step.server}} :: ${{step.method}} <em>(${{step.taint_state}})</em></div>` +
        `<div style="font-size:12px; margin-top:4px;">${{step.detail}}</div>` +
        `<pre>${{JSON.stringify(step.jsonrpc_preview, null, 2)}}</pre>`;
      traceConsole.appendChild(card);
    }}, idx * 90);
  }});
}}

function updateProgress() {{
  progressHeadline.textContent = `${{clearedVaults.size}} / ${{CATALOG.vaults.length}} VAULTS PATCHED`;
  vaultGrid.innerHTML = "";
  CATALOG.vaults.forEach(v => {{
    const div = document.createElement("div");
    div.className = "v-pip" + (clearedVaults.has(v.vault_id) ? " done" : "");
    div.textContent = `V${{String(v.vault_id).padStart(2, "0")}}`;
    vaultGrid.appendChild(div);
  }});
  if (clearedVaults.size > 0) {{
    lessonsList.innerHTML = CATALOG.vaults
      .filter(v => clearedVaults.has(v.vault_id))
      .map(v => `<div style="margin-bottom:8px;"><strong style="color:var(--emerald);">V${{String(v.vault_id).padStart(2, "0")}}:</strong> ${{v.mitigation_summary}}</div>`)
      .join("");
  }}
}}

function loadVaultView() {{
  const v = currentVault();
  categoryBadge.textContent = v.category;
  conceptSummary.textContent = v.concept_summary;
  architectureDiagram.innerHTML = v.tools.map(t =>
    `<div class="tool-node"><strong>${{t.server}}.${{t.name}}</strong><br><span style="color:var(--muted);">zone: ${{t.trust_zone}}</span></div>`
  ).join("");
  guidanceList.innerHTML = v.guidance_notes.map(g => `<li style="margin-bottom:6px;">${{g}}</li>`).join("");
  setSelectedControls([]);
  renderTrace(localSimulate(v, []));
}}

async function runAttempt(controls) {{
  const v = currentVault();
  if (STANDALONE) {{
    renderTrace(localSimulate(v, controls));
    return;
  }}
  const resp = await fetch("/api/attempt", {{
    method: "POST",
    headers: {{ "Content-Type": "application/json" }},
    body: JSON.stringify({{ vault_id: v.vault_id, active_controls: controls }})
  }});
  renderTrace(await resp.json());
}}

async function verifyPatch() {{
  const v = currentVault();
  const controls = selectedControls();
  let data;
  if (STANDALONE) {{
    data = localSimulate(v, controls);
  }} else {{
    const resp = await fetch("/api/blue_patch", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ vault_id: v.vault_id, selected_controls: controls }})
    }});
    data = await resp.json();
  }}
  if (data.boundary_isolated) {{
    clearedVaults.add(v.vault_id);
    updateProgress();
  }}
  renderTrace(data);
}}

CATALOG.vaults.forEach(v => {{
  const opt = document.createElement("option");
  opt.value = String(v.vault_id);
  opt.textContent = `Vault ${{String(v.vault_id).padStart(2, "0")}} — ${{v.title}}`;
  vaultSelect.appendChild(opt);
}});

CATALOG.controls.forEach(c => {{
  const label = document.createElement("label");
  label.className = "ctrl-card";
  label.innerHTML = `<input type="checkbox" name="ctrl" value="${{c.control_id}}">` +
    `<div><strong style="color:var(--cyan);">${{c.label}}</strong><div style="color:var(--muted); margin-top:2px;">${{c.summary}}</div></div>`;
  controlsGrid.appendChild(label);
}});

vaultSelect.addEventListener("change", loadVaultView);
document.getElementById("runTraceBtn").addEventListener("click", () => runAttempt([]));
document.getElementById("verifyPatchBtn").addEventListener("click", verifyPatch);
document.getElementById("recommendBtn").addEventListener("click", () => {{
  setSelectedControls(currentVault().recommended_controls);
}});
document.getElementById("modeTraceBtn").addEventListener("click", () => {{
  modeIndicator.textContent = "MODE: FLOW EXPLORER";
}});
document.getElementById("modeBlueBtn").addEventListener("click", () => {{
  modeIndicator.textContent = "MODE: BLUE-TEAM ARCHITECT";
}});
document.getElementById("downloadCertBtn").addEventListener("click", () => {{
  const count = clearedVaults.size || 10;
  if (!STANDALONE) {{
    window.open(`/api/certificate.svg?cleared=${{count}}`, "_blank");
    return;
  }}
  const blob = new Blob([FALLBACK_SVG], {{ type: "image/svg+xml" }});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "mcp-heist-clearance.svg";
  link.click();
  URL.revokeObjectURL(url);
}});

updateProgress();
loadVaultView();
</script>
</body>
</html>
"""


def dispatch_api_request(method: str, raw_path: str, body: bytes = b"") -> tuple[int, str, bytes]:
    """Pure HTTP route dispatcher returning `(status_code, content_type, payload_bytes)`."""
    parsed = urllib.parse.urlparse(raw_path)
    route = parsed.path
    query = urllib.parse.parse_qs(parsed.query)

    if method == "GET" and route == "/":
        html_doc = render_arcade_html(standalone=False)
        return (200, "text/html; charset=utf-8", html_doc.encode("utf-8"))

    if method == "GET" and route == "/api/vaults":
        payload = json.dumps(build_catalog_payload(), indent=2).encode("utf-8")
        return (200, "application/json; charset=utf-8", payload)

    if method == "GET" and route == "/api/certificate.svg":
        raw_cleared = query.get("cleared", ["10"])[0]
        try:
            cleared = int(raw_cleared)
        except ValueError:
            cleared = 10
        rank = query.get("rank", [""])[0] or None
        handle = query.get("handle", ["DEFENDER"])[0]
        svg = render_certificate_svg(cleared_vaults=cleared, rank=rank, handle=handle)
        return (200, "image/svg+xml; charset=utf-8", svg.encode("utf-8"))

    if method == "POST" and route in {"/api/attempt", "/api/blue_patch"}:
        try:
            data = json.loads(body.decode("utf-8") or "{}")
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object.")
            vault_id = int(data.get("vault_id", 1))
        except (ValueError, json.JSONDecodeError) as err:
            err_bytes = json.dumps({"error": str(err)}).encode("utf-8")
            return (400, "application/json; charset=utf-8", err_bytes)

        try:
            if route == "/api/attempt":
                raw_ctrls = data.get("active_controls", [])
                controls = [str(item) for item in raw_ctrls] if isinstance(raw_ctrls, list) else []
                sim = simulate_vault(vault_id, controls)
                return (200, "application/json; charset=utf-8", json.dumps(sim.to_dict()).encode("utf-8"))

            raw_selected = data.get("selected_controls", [])
            selected = [str(item) for item in raw_selected] if isinstance(raw_selected, list) else []
            verified = apply_blue_patch(vault_id, selected)
            return (200, "application/json; charset=utf-8", json.dumps(verified.to_dict()).encode("utf-8"))
        except ValueError as err:
            err_bytes = json.dumps({"error": str(err)}).encode("utf-8")
            return (400, "application/json; charset=utf-8", err_bytes)

    not_found = json.dumps({"error": f"Route not found: {method} {route}"}).encode("utf-8")
    return (404, "application/json; charset=utf-8", not_found)


class ArcadeRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler serving the local Cyberpunk CRT Browser Arcade."""

    def do_GET(self) -> None:
        status, content_type, payload = dispatch_api_request("GET", self.path)
        self._write_response(status, content_type, payload)

    def do_POST(self) -> None:
        length_header = self.headers.get("Content-Length", "0")
        try:
            length = max(0, min(int(length_header), 65536))
        except ValueError:
            length = 0
        body = self.rfile.read(length) if length > 0 else b""
        status, content_type, payload = dispatch_api_request("POST", self.path, body)
        self._write_response(status, content_type, payload)

    def log_message(self, format: str, *args: object) -> None:
        """Silence noisy per-request stderr logging during interactive sessions."""
        return

    def _write_response(self, status: int, content_type: str, payload: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)


def export_arcade_html(output_path: Path) -> Path:
    """Export a self-contained offline HTML bundle of the 10-vault browser arcade."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_arcade_html(standalone=True), encoding="utf-8")
    return output_path


def serve_arcade(
    host: str = "127.0.0.1",
    port: int = 8777,
    *,
    open_browser: bool = True,
) -> None:
    """Start the local browser arcade HTTP server on loopback."""
    with ThreadingHTTPServer((host, port), ArcadeRequestHandler) as server:
        actual_port = server.server_address[1]
        url = f"http://{host}:{actual_port}"
        print(f"[mcp-heist] Cyberpunk Browser Arcade online at {url} (Ctrl+C to stop)")
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[mcp-heist] Arcade server stopped.")
