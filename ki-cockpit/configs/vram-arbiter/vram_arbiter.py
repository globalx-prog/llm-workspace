#!/usr/bin/env python3
"""
🛡️ Auto-VRAM-Arbiter & Konfigurierbare 1-Klick-Schaltzentrale (AMD W7800 48 GB).
Verhindert Engine-übergreifende VRAM-Kollisionen zwischen:
  - Ollama (:11434)
  - Strata 125B (:8080)
  - llama-speedup / llama-swap (:5002)
  - ComfyUI (:8188)
Konfiguration persistent über /app/config/settings.json + Live-Web-UI (:3003).
Verbraucht selbst 0 MB GPU-VRAM.
"""

import collections
import datetime
import glob
import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SYS_DRM = "/host_sys/class/drm"
SETTINGS_PATH = "/app/config/settings.json"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
STRATA_URL = os.environ.get("STRATA_URL", "http://host.docker.internal:8080")
SPEEDUP_URL = os.environ.get("SPEEDUP_URL", "http://llama-speedup:8080")
COMFY_URL = os.environ.get("COMFY_URL", "http://host.docker.internal:8188")

DEFAULT_SETTINGS = {
    "mode": "threshold",          # "threshold" | "exclusive" | "passive"
    "evict_threshold_gib": 39.2,  # Ab wie viel GiB ältere Idle-Engines geräumt werden
    "safe_limit_gib": 41.0,       # Rote Wayland-Stabilitätslinie
    "poll_seconds": 2.5,          # Prüfintervall in Sekunden
    "pinned_engines": [],         # Engines, die nie automatisch entladen werden dürfen
}

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class ArbiterState:
    def __init__(self):
        self.lock = threading.Lock()
        self.settings = dict(DEFAULT_SETTINGS)
        self.load_settings()
        self.loaded_since: dict[str, float] = {}
        self.events = collections.deque(maxlen=40)
        self.evictions_count = 0
        self.add_event(
            f"🛡️ Auto-VRAM-Arbiter bereit (Modus: {self.mode_label()}, Schwelle: {self.settings['evict_threshold_gib']} GiB)."
        )

    def load_settings(self):
        try:
            if os.path.isfile(SETTINGS_PATH):
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                for k, v in DEFAULT_SETTINGS.items():
                    if k in loaded:
                        self.settings[k] = loaded[k]
        except Exception:
            pass

    def save_settings(self):
        try:
            tmp = SETTINGS_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            os.replace(tmp, SETTINGS_PATH)
        except Exception:
            pass

    def mode_label(self) -> str:
        m = self.settings.get("mode", "threshold")
        th = self.settings.get("evict_threshold_gib", 39.2)
        if m == "exclusive":
            return "🔒 Exklusiv (Immer 1 Engine)"
        if m == "passive":
            return "⚪ Passiv (Nur Manuell)"
        return f"🟢 Parallel ≤ {th:.1f} GiB"

    def add_event(self, msg: str):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.events.appendleft(f"[{ts}] {msg}")


STATE = ArbiterState()


def read_int(path: str, default: int = 0) -> int:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except Exception:
        return default


def read_gpu_vram() -> tuple[float, float]:
    for card_dev in sorted(glob.glob(f"{SYS_DRM}/card[0-9]*/device")):
        vt = os.path.join(card_dev, "mem_info_vram_total")
        vu = os.path.join(card_dev, "mem_info_vram_used")
        if os.path.isfile(vt):
            total_gib = read_int(vt, 0) / (1024 ** 3)
            used_gib = read_int(vu, 0) / (1024 ** 3)
            return used_gib, (total_gib if total_gib > 0 else 45.0)
    return 0.0, 45.0


def http_json(url: str, method: str = "GET", payload: dict | None = None, timeout: float = 2.5):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with OPENER.open(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw.strip() else {"ok": True}
    except Exception:
        return None


def http_text(url: str, method: str = "GET", timeout: float = 4.0) -> bool:
    req = urllib.request.Request(url, method=method)
    try:
        with OPENER.open(req, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def probe_engines() -> dict[str, dict]:
    now = time.time()
    with STATE.lock:
        pinned = set(STATE.settings.get("pinned_engines", []))

    engines: dict[str, dict] = {}

    # 1. Ollama (:11434)
    ps = http_json(f"{OLLAMA_URL}/api/ps", timeout=1.5)
    ol_models = []
    ol_vram = 0.0
    if ps and isinstance(ps.get("models"), list):
        for m in ps["models"]:
            nm = m.get("name", "modell")
            sz = m.get("size_vram", m.get("size", 0)) / (1024 ** 3)
            ol_models.append(f"{nm} ({sz:.1f} GiB)")
            ol_vram += sz
    engines["ollama"] = {
        "id": "ollama",
        "title": "Ollama GPU-Server (:11434)",
        "online": ps is not None,
        "loaded": len(ol_models) > 0,
        "busy": False,
        "pinned": "ollama" in pinned,
        "vram_gib": round(ol_vram, 2),
        "detail": ", ".join(ol_models) if ol_models else "Leer (0 Modelle im VRAM)",
        "ui_url": "http://127.0.0.1:3000",
    }

    # 2. Strata On-Demand Proxy (:8080)
    st = http_json(f"{STRATA_URL}/admin/status", timeout=1.5)
    st_proxy_online = st is not None and "strata_running" in st
    if st_proxy_online:
        st_loaded = bool(st.get("strata_running"))
        st_busy = bool(st.get("active_requests", 0) > 0)
        st_mod = st.get("active_model")
        st_detail = f"Aktiv: {st_mod} (Idle {st.get('idle_seconds', 0)}s)" if st_loaded else "Standby (On-Demand 0 GiB)"
        st_online = True
    else:
        # Prüfe ob Strata direkt (ohne On-Demand-Proxy) auf :8080 läuft
        direct_models = http_json(f"{STRATA_URL}/v1/models", timeout=1.2)
        st_online = direct_models is not None
        st_loaded = st_online
        st_busy = False
        st_detail = "Direktstart aktiv (:8080 ohne Proxy)" if st_online else "Offline"

    engines["strata"] = {
        "id": "strata",
        "title": "Strata HIP 125B (:8080)",
        "online": st_online,
        "proxy_mode": st_proxy_online,
        "loaded": st_loaded,
        "busy": st_busy,
        "pinned": "strata" in pinned,
        "vram_gib": 42.0 if st_loaded else 0.0,
        "detail": st_detail,
        "ui_url": "http://127.0.0.1:8080/v1/models",
    }

    # 3. llama-speedup / llama-swap (:5002)
    sp = http_json(f"{SPEEDUP_URL}/running", timeout=1.5)
    sp_list = []
    if sp and isinstance(sp.get("running"), list):
        for item in sp["running"]:
            sp_list.append(item.get("model", "modell") if isinstance(item, dict) else str(item))
    engines["speedup"] = {
        "id": "speedup",
        "title": "llama-speedup / llama-swap (:5002)",
        "online": sp is not None,
        "loaded": len(sp_list) > 0,
        "busy": False,
        "pinned": "speedup" in pinned,
        "vram_gib": 40.0 if sp_list else 0.0,
        "detail": ", ".join(sp_list) if sp_list else "Leer (TTL 15m · Web-UI bereit)",
        "ui_url": "http://127.0.0.1:5002/ui/",
    }

    # 4. ComfyUI (:8188)
    cf_stats = http_json(f"{COMFY_URL}/system_stats", timeout=1.5)
    cf_queue = http_json(f"{COMFY_URL}/queue", timeout=1.5)
    cf_torch_gib = 0.0
    if cf_stats and isinstance(cf_stats.get("devices"), list) and cf_stats["devices"]:
        cf_torch_gib = cf_stats["devices"][0].get("torch_vram_total", 0) / (1024 ** 3)
    q_run = len(cf_queue.get("queue_running", [])) if cf_queue else 0
    q_pend = len(cf_queue.get("queue_pending", [])) if cf_queue else 0
    cf_loaded = cf_torch_gib > 0.45
    engines["comfyui"] = {
        "id": "comfyui",
        "title": "ComfyUI Studio (:8188)",
        "online": cf_stats is not None,
        "loaded": cf_loaded,
        "busy": (q_run + q_pend) > 0,
        "pinned": "comfyui" in pinned,
        "vram_gib": round(cf_torch_gib, 2),
        "detail": (
            f"Rendert aktiv ({q_run} Job, {cf_torch_gib:.1f} GiB)"
            if (q_run + q_pend) > 0
            else (f"Cache belegt ({cf_torch_gib:.1f} GiB PyTorch)" if cf_loaded else "Leer (Bereit für Bild/Video/3D)")
        ),
        "ui_url": "http://127.0.0.1:8188",
    }

    with STATE.lock:
        for eid, info in engines.items():
            if info["loaded"]:
                if eid not in STATE.loaded_since:
                    STATE.loaded_since[eid] = now
                info["loaded_since"] = STATE.loaded_since[eid]
            else:
                STATE.loaded_since.pop(eid, None)
                info["loaded_since"] = 0.0

    return engines


def unload_engine(engine_id: str, reason: str = "Manuell") -> tuple[bool, str]:
    if engine_id == "ollama":
        ps = http_json(f"{OLLAMA_URL}/api/ps", timeout=2.0)
        unloaded = []
        if ps and isinstance(ps.get("models"), list):
            for m in ps["models"]:
                nm = m.get("name")
                if nm:
                    http_json(
                        f"{OLLAMA_URL}/api/generate",
                        method="POST",
                        payload={"model": nm, "keep_alive": 0},
                        timeout=8.0,
                    )
                    unloaded.append(nm)
        msg = f"Ollama entladen ({', '.join(unloaded) if unloaded else 'bereits leer'}) [{reason}]"
        STATE.add_event(f"🦙 {msg}")
        return True, msg

    if engine_id == "strata":
        res = http_json(f"{STRATA_URL}/admin/unload", method="POST", payload={}, timeout=15.0)
        if res is not None and res.get("status") == "unloaded":
            msg = f"Strata 125B via Proxy entladen [{reason}]"
            STATE.add_event(f"🚀 {msg}")
            return True, msg
        # Prüfe ob Strata überhaupt geladen ist
        direct = http_json(f"{STRATA_URL}/v1/models", timeout=1.2)
        if direct is None:
            msg = f"Strata bereits gestoppt [{reason}]"
            STATE.add_event(f"🚀 {msg}")
            return True, msg
        msg = "Strata läuft im Direktmodus ohne Proxy — Host-Fallback (pkill) erforderlich"
        STATE.add_event(f"⚠️ {msg}")
        return False, msg

    if engine_id == "speedup":
        ok = http_text(f"{SPEEDUP_URL}/unload", method="GET", timeout=8.0)
        msg = f"llama-speedup (:5002) entladen [{reason}]" if ok else "llama-speedup nicht erreichbar"
        STATE.add_event(f"⚡ {msg}")
        return ok, msg

    if engine_id == "comfyui":
        cf_queue = http_json(f"{COMFY_URL}/queue", timeout=1.5)
        if cf_queue and cf_queue.get("queue_running"):
            msg = "ComfyUI rendert gerade aktiv — Entladen zum Schutz übersprungen!"
            STATE.add_event(f"⚠️ {msg}")
            return False, msg
        res = http_json(
            f"{COMFY_URL}/free",
            method="POST",
            payload={"unload_models": True, "free_memory": True},
            timeout=5.0,
        )
        ok = res is not None
        msg = f"ComfyUI PyTorch-VRAM geleert [{reason}]" if ok else "ComfyUI offline / übersprungen"
        STATE.add_event(f"🎨 {msg}")
        return True, msg

    return False, f"Unbekannte Engine: {engine_id}"


def prepare_for(target_id: str, reason: str = "Switch") -> dict:
    results = []
    all_ok = True
    for eid in ("ollama", "strata", "speedup", "comfyui"):
        if eid != target_id:
            ok, msg = unload_engine(eid, reason=f"{reason} -> Platz für {target_id}")
            if not ok and eid == "strata":
                all_ok = False
            results.append({"engine": eid, "ok": ok, "msg": msg})
    return {"status": "ok" if all_ok else "partial_host_needed", "target": target_id, "actions": results}


def watchdog_loop():
    while True:
        with STATE.lock:
            poll_s = float(STATE.settings.get("poll_seconds", 2.5))
            mode = STATE.settings.get("mode", "threshold")
            threshold = float(STATE.settings.get("evict_threshold_gib", 39.2))
            pinned = set(STATE.settings.get("pinned_engines", []))

        time.sleep(max(1.0, min(30.0, poll_s)))
        if mode == "passive":
            continue

        try:
            used_gib, _ = read_gpu_vram()
            engines = probe_engines()
            loaded_engines = [e for e in engines.values() if e["loaded"]]

            if len(loaded_engines) < 2:
                continue

            should_evict = (mode == "exclusive") or (mode == "threshold" and used_gib >= threshold)
            if not should_evict:
                continue

            # Älteste nicht-beschäftigte und nicht-gepinnte Engine entladen
            candidates = sorted(
                [e for e in loaded_engines if not e["busy"] and e["id"] not in pinned],
                key=lambda x: x.get("loaded_since", 0.0),
            )
            # Im Exklusiv-Modus darf die neueste Engine bleiben, nur ältere werden geräumt
            if mode == "exclusive" and len(loaded_engines) >= 2:
                newest = max(loaded_engines, key=lambda x: x.get("loaded_since", 0.0))
                candidates = [c for c in candidates if c["id"] != newest["id"]]

            if candidates:
                victim = candidates[0]
                with STATE.lock:
                    STATE.evictions_count += 1
                unload_engine(
                    victim["id"],
                    reason=(
                        f"Auto-Exklusiv (neu: {newest['id']})"
                        if mode == "exclusive"
                        else f"Auto-Schutz bei {used_gib:.1f} GiB (Schwelle {threshold:.1f} GiB)"
                    ),
                )
        except Exception:
            pass


def build_status_payload() -> dict:
    used_gib, total_gib = read_gpu_vram()
    engines = probe_engines()
    loaded_names = [e["id"].upper() for e in engines.values() if e["loaded"]]
    with STATE.lock:
        cfg = dict(STATE.settings)
        mode_lbl = STATE.mode_label()
        evictions = STATE.evictions_count
        events = list(STATE.events)

    pinned_str = ", ".join(p.upper() for p in cfg.get("pinned_engines", []))
    return {
        "vram_used_gib": round(used_gib, 2),
        "vram_total_gib": round(total_gib, 1),
        "safe_limit_gib": float(cfg.get("safe_limit_gib", 41.0)),
        "settings": cfg,
        "auto_guard_str": mode_lbl + (f" · 📌 {pinned_str}" if pinned_str else ""),
        "loaded_engines_str": ", ".join(loaded_names) if loaded_names else "Keine (Alle Engines frei)",
        "evictions_str": f"{evictions} Auto-Bereinigungen",
        "engines": engines,
        "events": events,
    }


HTML_PAGE = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>🛡️ W7800 VRAM-Arbiter & Einstellungen</title>
  <style>
    :root {
      --bg:#0f172a; --panel:#1e293b; --panel2:#162032; --border:#334155;
      --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --green:#22c55e; --amber:#f59e0b; --red:#ef4444;
    }
    * { box-sizing:border-box; }
    body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); padding:22px; }
    .wrap { max-width:1180px; margin:0 auto; }
    .top { display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; margin-bottom:18px; }
    .btn {
      cursor:pointer; background:var(--panel); color:var(--text); border:1px solid var(--border);
      padding:8px 13px; border-radius:8px; font-size:13px; font-weight:600; text-decoration:none; display:inline-flex; align-items:center; gap:6px;
    }
    .btn:hover { border-color:var(--accent); color:var(--accent); }
    .btn-danger { background:rgba(239,68,68,0.14); border-color:rgba(239,68,68,0.45); color:#fca5a5; }
    .btn-danger:hover { border-color:var(--red); color:#fff; }
    .btn-primary { background:rgba(56,189,248,0.16); border-color:rgba(56,189,248,0.5); color:var(--accent); }
    .btn-pin-on { background:rgba(245,158,11,0.2); border-color:#f59e0b; color:#fcd34d; }
    .card { background:var(--panel2); border:1px solid var(--border); border-radius:12px; padding:18px; margin-bottom:16px; }
    .bar-bg { height:24px; background:#0b1120; border-radius:999px; border:1px solid var(--border); position:relative; overflow:hidden; margin:10px 0 8px; }
    .bar-fill { height:100%; background:linear-gradient(90deg,#0ea5e9,#22c55e); transition:width 0.4s; }
    .bar-thresh { position:absolute; top:0; bottom:0; width:2px; background:var(--amber); }
    .bar-limit { position:absolute; top:0; bottom:0; width:2.5px; background:var(--red); }
    .presets { display:grid; grid-template-columns:repeat(auto-fit,minmax(195px,1fr)); gap:10px; margin-top:12px; }
    .cfg-row { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:14px; align-items:end; }
    .cfg-field label { display:block; font-size:12.5px; color:var(--muted); margin-bottom:5px; font-weight:600; }
    .cfg-field select, .cfg-field input {
      width:100%; padding:8px 10px; border-radius:7px; border:1px solid var(--border);
      background:var(--bg); color:var(--text); font-size:13.5px;
    }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:14px; margin-bottom:16px; }
    .eng { background:var(--panel2); border:1px solid var(--border); border-radius:10px; padding:15px; display:flex; flex-direction:column; justify-content:space-between; gap:12px; }
    .badge { font-size:12px; padding:3px 9px; border-radius:999px; font-weight:600; }
    .b-loaded { background:rgba(245,158,11,0.18); color:#fcd34d; }
    .b-free { background:rgba(34,197,94,0.16); color:#86efac; }
    .log { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12.5px; background:#0b1120; border:1px solid var(--border); border-radius:8px; padding:12px; max-height:200px; overflow-y:auto; color:var(--muted); }
    .log div { padding:3px 0; border-bottom:1px solid rgba(51,65,85,0.35); }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top">
      <div>
        <h2 style="margin:0;">🛡️ W7800 Auto-VRAM-Arbiter & Schaltzentrale</h2>
        <div style="color:var(--muted);font-size:13.5px;margin-top:4px;">Zentrale Speichersteuerung & Regeln für Ollama (:11434), Strata (:8080), llama-swap (:5002) & ComfyUI (:8188)</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn" href="http://127.0.0.1:3001">⬅ KI-Cockpit (:3001)</a>
        <a class="btn btn-primary" href="http://127.0.0.1:5002/ui/" target="_blank">⚡ llama-swap UI (:5002/ui)</a>
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;font-weight:600;font-size:14px;flex-wrap:wrap;gap:8px;">
        <span id="vramLabel">W7800 VRAM: Lade...</span>
        <span style="font-size:12.5px;color:var(--muted);">🟠 Gelb = Auto-Räum-Schwelle · 🔴 Rot = Wayland-Limit</span>
      </div>
      <div class="bar-bg">
        <div class="bar-fill" id="vramBar" style="width:4%;"></div>
        <div class="bar-thresh" id="threshLine" style="left:87%;"></div>
        <div class="bar-limit" id="limitLine" style="left:91.1%;"></div>
      </div>
      <div class="presets">
        <button class="btn btn-danger" onclick="act('/api/free-all')">🧹 Alle 4 Engines sofort entladen</button>
        <button class="btn" onclick="act('/api/prepare/comfyui')">🎨 Platz für ComfyUI (Video / 3D)</button>
        <button class="btn" onclick="act('/api/prepare/ollama')">🦙 Platz für Ollama machen</button>
        <button class="btn" onclick="act('/api/prepare/strata')">🚀 Platz für Strata 125B</button>
        <button class="btn" onclick="act('/api/prepare/speedup')">⚡ Platz für Speculative 70B</button>
      </div>
    </div>

    <div class="card">
      <h4 style="margin:0 0 12px;">⚙️ Arbiter-Regeln & Schwellwerte anpassen (persistent gespeichert)</h4>
      <div class="cfg-row">
        <div class="cfg-field">
          <label>Strategie / Modus</label>
          <select id="cfgMode">
            <option value="threshold">🟢 Parallel erlauben bis GiB-Schwelle (Empfohlen)</option>
            <option value="exclusive">🔒 Strikt Exklusiv (Immer nur 1 aktive Engine im VRAM)</option>
            <option value="passive">⚪ Passiv (Kein Auto-Entladen, nur 1-Klick-Buttons)</option>
          </select>
        </div>
        <div class="cfg-field">
          <label>Auto-Räum-Schwelle (GiB)</label>
          <input type="number" id="cfgThresh" step="0.5" min="20" max="44"/>
        </div>
        <div class="cfg-field">
          <label>Wayland-Sicherheitsgrenze (GiB)</label>
          <input type="number" id="cfgLimit" step="0.5" min="35" max="44.5"/>
        </div>
        <div class="cfg-field">
          <label>Prüf-Intervall (Sekunden)</label>
          <input type="number" id="cfgPoll" step="0.5" min="1" max="30"/>
        </div>
        <div>
          <button class="btn btn-primary" style="width:100%;justify-content:center;padding:9px 14px;" onclick="saveConfig()" id="saveBtn">💾 Regeln speichern</button>
        </div>
      </div>
    </div>

    <div class="grid" id="enginesGrid"></div>

    <div class="card">
      <h4 style="margin:0 0 10px;">📜 Live-Ereignisprotokoll (Auto-Arbiter, CLI & Web-Schaltvorgänge)</h4>
      <div class="log" id="eventLog"></div>
    </div>
  </div>

  <script>
    let formInitialized = false;

    async function refresh() {
      try {
        const r = await fetch('/api/status');
        const d = await r.json();
        const pct = Math.min(100, (d.vram_used_gib / d.vram_total_gib) * 100);
        document.getElementById('vramLabel').textContent =
          `W7800 VRAM: ${d.vram_used_gib} / ${d.vram_total_gib} GiB (${Math.max(0, (d.safe_limit_gib - d.vram_used_gib)).toFixed(2)} GiB Reserve bis Limit · ${d.auto_guard_str})`;
        const bar = document.getElementById('vramBar');
        bar.style.width = pct + '%';
        bar.style.background = d.vram_used_gib > d.safe_limit_gib ? '#ef4444' :
          (d.vram_used_gib >= d.settings.evict_threshold_gib ? '#f59e0b' : 'linear-gradient(90deg,#0ea5e9,#22c55e)');

        document.getElementById('threshLine').style.left = Math.min(99, (d.settings.evict_threshold_gib / d.vram_total_gib) * 100) + '%';
        document.getElementById('limitLine').style.left = Math.min(99.5, (d.safe_limit_gib / d.vram_total_gib) * 100) + '%';

        if (!formInitialized) {
          document.getElementById('cfgMode').value = d.settings.mode;
          document.getElementById('cfgThresh').value = d.settings.evict_threshold_gib;
          document.getElementById('cfgLimit').value = d.settings.safe_limit_gib;
          document.getElementById('cfgPoll').value = d.settings.poll_seconds;
          formInitialized = true;
        }

        const grid = document.getElementById('enginesGrid');
        grid.innerHTML = Object.values(d.engines).map(e => `
          <div class="eng">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                <strong>${e.title}</strong>
                <span class="badge ${e.loaded ? 'b-loaded' : 'b-free'}">${e.loaded ? 'Im VRAM' : 'Frei'}</span>
              </div>
              <div style="color:var(--muted);font-size:13px;margin-top:8px;">${e.detail}</div>
            </div>
            <div style="display:flex;gap:7px;">
              <button class="btn btn-danger" style="flex:1;justify-content:center;" onclick="act('/api/unload/${e.id}')">Entladen</button>
              <button class="btn ${e.pinned ? 'btn-pin-on' : ''}" title="Vor automatischem Entladen schützen" onclick="togglePin('${e.id}')">${e.pinned ? '📌 Geschützt' : '📌 Pin'}</button>
              <a class="btn" href="${e.ui_url}" target="_blank">↗</a>
            </div>
          </div>
        `).join('');

        document.getElementById('eventLog').innerHTML = d.events.map(ev => `<div>${ev}</div>`).join('');
      } catch (e) {}
    }

    async function act(url) {
      await fetch(url, {method:'POST'});
      setTimeout(refresh, 250);
    }

    async function togglePin(eid) {
      await fetch('/api/pin/' + eid, {method:'POST'});
      refresh();
    }

    async function saveConfig() {
      const payload = {
        mode: document.getElementById('cfgMode').value,
        evict_threshold_gib: parseFloat(document.getElementById('cfgThresh').value),
        safe_limit_gib: parseFloat(document.getElementById('cfgLimit').value),
        poll_seconds: parseFloat(document.getElementById('cfgPoll').value),
      };
      await fetch('/api/settings', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify(payload)
      });
      const btn = document.getElementById('saveBtn');
      btn.textContent = '✅ Gespeichert!';
      setTimeout(() => btn.textContent = '💾 Regeln speichern', 1500);
      refresh();
    }

    refresh();
    setInterval(refresh, 3000);
  </script>
</body>
</html>
"""


class ArbiterHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, data: dict):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/api/status") or self.path == "/health":
            self._send_json(200, build_status_payload())
            return
        payload = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw_body = self.rfile.read(length) if length > 0 else b""

        if self.path == "/api/free-all":
            results = []
            all_ok = True
            for e in ("ollama", "strata", "speedup", "comfyui"):
                ok, msg = unload_engine(e, "Alle entladen")
                if not ok and e == "strata":
                    all_ok = False
                results.append(msg)
            self._send_json(200, {"status": "ok" if all_ok else "partial_host_needed", "results": results})
            return

        if self.path.startswith("/api/unload/"):
            eid = self.path.split("/api/unload/", 1)[1].strip("/")
            ok, msg = unload_engine(eid, "Manuell")
            self._send_json(200 if ok else 409, {"ok": ok, "msg": msg})
            return

        if self.path.startswith("/api/prepare/"):
            tid = self.path.split("/api/prepare/", 1)[1].strip("/")
            self._send_json(200, prepare_for(tid, reason="Prepare-API"))
            return

        if self.path.startswith("/api/pin/"):
            eid = self.path.split("/api/pin/", 1)[1].strip("/")
            with STATE.lock:
                pins = list(STATE.settings.get("pinned_engines", []))
                if eid in pins:
                    pins.remove(eid)
                    action_txt = f"📌 Schutz für '{eid}' aufgehoben."
                else:
                    pins.append(eid)
                    action_txt = f"📌 '{eid}' geschützt (wird nicht automatisch entladen)."
                STATE.settings["pinned_engines"] = pins
                STATE.save_settings()
            STATE.add_event(action_txt)
            self._send_json(200, {"pinned_engines": pins})
            return

        if self.path == "/api/settings":
            try:
                upd = json.loads(raw_body.decode("utf-8")) if raw_body else {}
            except Exception:
                self._send_json(400, {"error": "invalid json"})
                return
            with STATE.lock:
                if upd.get("mode") in ("threshold", "exclusive", "passive"):
                    STATE.settings["mode"] = upd["mode"]
                if "evict_threshold_gib" in upd:
                    STATE.settings["evict_threshold_gib"] = round(
                        max(15.0, min(44.5, float(upd["evict_threshold_gib"]))), 1
                    )
                if "safe_limit_gib" in upd:
                    STATE.settings["safe_limit_gib"] = round(
                        max(30.0, min(44.8, float(upd["safe_limit_gib"]))), 1
                    )
                if "poll_seconds" in upd:
                    STATE.settings["poll_seconds"] = round(
                        max(1.0, min(30.0, float(upd["poll_seconds"]))), 1
                    )
                STATE.save_settings()
                lbl = STATE.mode_label()
            STATE.add_event(f"⚙️ Regeln aktualisiert: {lbl} (Poll {STATE.settings['poll_seconds']}s)")
            self._send_json(200, {"status": "saved", "settings": STATE.settings})
            return

        self._send_json(404, {"error": "not found"})

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    t = threading.Thread(target=watchdog_loop, daemon=True)
    t.start()
    server = ThreadingHTTPServer(("0.0.0.0", 3003), ArbiterHandler)
    server.serve_forever()
