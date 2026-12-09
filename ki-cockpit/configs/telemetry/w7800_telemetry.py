#!/usr/bin/env python3
"""
Read-Only Live-Telemetrie für AMD Radeon PRO W7800 (48 GB) & Lokale KI-Engines.
Verbraucht 0 MB GPU-VRAM (liest ausschließlich Kernel-sysfs & lokale HTTP-Status-APIs).
"""

import glob
import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

SYS_DRM = "/host_sys/class/drm"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
STRATA_URL = os.environ.get("STRATA_URL", "http://host.docker.internal:8080")
SAFE_VRAM_LIMIT_GIB = 41.0


def read_int(path: str, default: int = 0) -> int:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except Exception:
        return default


def find_amd_gpu():
    for card_dev in sorted(glob.glob(f"{SYS_DRM}/card[0-9]*/device")):
        vram_total = os.path.join(card_dev, "mem_info_vram_total")
        if os.path.isfile(vram_total):
            hwmons = sorted(glob.glob(os.path.join(card_dev, "hwmon/hwmon*")))
            hwmon = hwmons[0] if hwmons else ""
            return card_dev, hwmon
    return "", ""


def fetch_json(url: str, timeout: float = 1.2):
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def collect_metrics() -> dict:
    card_dev, hwmon = find_amd_gpu()

    total_b = read_int(os.path.join(card_dev, "mem_info_vram_total"), 0) if card_dev else 0
    used_b = read_int(os.path.join(card_dev, "mem_info_vram_used"), 0) if card_dev else 0

    total_gib = total_b / (1024 ** 3) if total_b else 45.0
    used_gib = used_b / (1024 ** 3)
    free_safe_gib = max(0.0, SAFE_VRAM_LIMIT_GIB - used_gib)

    if used_gib <= 36.0:
        guard = f"🟢 Sicher ({used_gib:.1f} / 41 GiB)"
    elif used_gib <= SAFE_VRAM_LIMIT_GIB:
        guard = f"🟡 Hoch ({used_gib:.1f} / 41 GiB)"
    else:
        guard = f"🔴 ÜBER LIMIT ({used_gib:.1f} GiB!)"

    edge_c = read_int(os.path.join(hwmon, "temp1_input"), 0) // 1000 if hwmon else 0
    junc_c = read_int(os.path.join(hwmon, "temp2_input"), 0) // 1000 if hwmon else 0
    vram_c = read_int(os.path.join(hwmon, "temp3_input"), 0) // 1000 if hwmon else 0
    fan_rpm = read_int(os.path.join(hwmon, "fan1_input"), 0) if hwmon else 0
    pwm_raw = read_int(os.path.join(hwmon, "pwm1"), 0) if hwmon else 0
    pwm_pct = round(pwm_raw * 100 / 255) if pwm_raw else 0

    p_avg_w = read_int(os.path.join(hwmon, "power1_average"), 0) // 1_000_000 if hwmon else 0
    p_cap_w = read_int(os.path.join(hwmon, "power1_cap"), 0) // 1_000_000 if hwmon else 0
    profile = "Boost 230W" if p_cap_w >= 225 else ("Daily 200W" if p_cap_w >= 190 else f"{p_cap_w}W")

    # Aktive Modelle in Ollama prüfen
    active_list = []
    ps_data = fetch_json(f"{OLLAMA_URL}/api/ps")
    if ps_data and isinstance(ps_data.get("models"), list):
        for m in ps_data["models"]:
            name = m.get("name", "unbekannt")
            sz_gib = m.get("size_vram", m.get("size", 0)) / (1024 ** 3)
            active_list.append(f"{name} ({sz_gib:.1f}G)")

    tags_data = fetch_json(f"{OLLAMA_URL}/api/tags")
    installed_count = len(tags_data.get("models", [])) if tags_data and isinstance(tags_data.get("models"), list) else 0

    strata_models = fetch_json(f"{STRATA_URL}/v1/models")
    strata_online = bool(strata_models)

    active_str = ", ".join(active_list) if active_list else ("Strata aktiv" if strata_online and used_gib > 10 else "Idle (0 Modelle geladen)")

    return {
        "vram_used_str": f"{used_gib:.2f} / {total_gib:.1f} GiB",
        "vram_free_safe_str": f"{free_safe_gib:.2f} GiB Reserve",
        "vram_guard": guard,
        "power_str": f"{p_avg_w} W / {p_cap_w} W ({profile})",
        "temp_hotspot_str": f"{junc_c} °C (Edge {edge_c} °C)",
        "temp_vram_str": f"{vram_c} °C",
        "fan_str": f"{fan_rpm} RPM ({pwm_pct}%)",
        "active_models_str": active_str,
        "ollama_models_count": f"{installed_count} lokal installiert",
        "strata_status": "Online (:8080)" if strata_online else "Standby",
    }


class TelemetryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/status") or self.path == "/":
            payload = json.dumps(collect_metrics()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8085), TelemetryHandler)
    server.serve_forever()
