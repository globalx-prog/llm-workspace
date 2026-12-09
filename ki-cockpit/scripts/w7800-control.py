#!/usr/bin/env python3
"""
Localhost-only GPU & Lüfter-Steuerungs-API für das KI-Cockpit (127.0.0.1:8086).
Steuert AMD Radeon PRO W7800 Power-Limit (LACT) und Lüfterprofile (gpu-fan-control.sh).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional, Tuple

SCRIPTS_DIR = "/home/clemi/Projekte/LLM/llm-optimierungen/scripts"
FAN_SCRIPT = os.path.join(SCRIPTS_DIR, "gpu-fan-control.sh")
DAILY_SCRIPT = os.path.join(SCRIPTS_DIR, "set-gpu-mode-daily.sh")
PERF_SCRIPT = os.path.join(SCRIPTS_DIR, "set-gpu-mode-performance.sh")
PID_FILE = "/tmp/w7800-fan-curve.pid"

VALID_FAN_PRESETS = {"auto", "silent", "balanced", "performance", "max", "daemon", "daemon-stop"}
LOCK = threading.Lock()
CURVE_STOP_EVENT: Optional[threading.Event] = None
CURVE_THREAD: Optional[threading.Thread] = None


def find_hwmon() -> str:
    for c in sorted(glob.glob("/sys/class/drm/card[0-9]*/device")):
        if os.path.isfile(os.path.join(c, "pp_power_profile_mode")) or os.path.isfile(
            os.path.join(c, "power_dpm_force_performance_level")
        ):
            for h in sorted(glob.glob(os.path.join(c, "hwmon/hwmon*"))):
                if os.path.isfile(os.path.join(h, "pwm1")):
                    return h
    return ""


def read_int(path: str, default: int = 0) -> int:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return default


def is_daemon_active() -> bool:
    if CURVE_THREAD is not None and CURVE_THREAD.is_alive():
        return True
    if not os.path.isfile(PID_FILE):
        return False
    try:
        pid = read_int(PID_FILE, 0)
        if pid <= 0:
            return False
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def write_sysfs(path: str, val: str) -> bool:
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{val}\n")
        return True
    except OSError:
        return False


def stop_curve_thread() -> None:
    global CURVE_STOP_EVENT, CURVE_THREAD
    if CURVE_STOP_EVENT is not None:
        CURVE_STOP_EVENT.set()
    if CURVE_THREAD is not None and CURVE_THREAD.is_alive():
        CURVE_THREAD.join(timeout=3.0)
    CURVE_STOP_EVENT = None
    CURVE_THREAD = None


def start_curve_thread() -> Tuple[bool, str]:
    global CURVE_STOP_EVENT, CURVE_THREAD
    stop_curve_thread()
    hwmon = find_hwmon()
    if not hwmon:
        return False, "No AMD hwmon device found"
    pwm_enable = os.path.join(hwmon, "pwm1_enable")
    pwm_file = os.path.join(hwmon, "pwm1")
    temp_junc = os.path.join(hwmon, "temp2_input")
    temp_edge = os.path.join(hwmon, "temp1_input")
    if not write_sysfs(pwm_enable, "1"):
        return False, "Cannot write pwm1_enable (run install-udev)"
    time.sleep(0.1)

    stop_ev = threading.Event()
    CURVE_STOP_EVENT = stop_ev

    def _loop() -> None:
        last_pwm = -1
        while not stop_ev.is_set():
            junc = read_int(temp_junc, 0) // 1000
            edge = read_int(temp_edge, 0) // 1000
            ref = junc if junc > 0 else edge
            if ref < 50:
                target = 89   # 35%
            elif ref < 60:
                target = 115  # 45%
            elif ref < 70:
                target = 140  # 55%
            elif ref < 80:
                target = 166  # 65%
            elif ref < 88:
                target = 199  # 78%
            else:
                target = 255  # 100%
            if target != last_pwm:
                if write_sysfs(pwm_file, str(target)):
                    last_pwm = target
            stop_ev.wait(2.0)

    t = threading.Thread(target=_loop, daemon=True, name="w7800-fan-curve")
    CURVE_THREAD = t
    t.start()
    return True, "Daemon curve started"


def get_status() -> dict:
    hwmon = find_hwmon()
    edge_c = read_int(os.path.join(hwmon, "temp1_input")) // 1000 if hwmon else 0
    junc_c = read_int(os.path.join(hwmon, "temp2_input")) // 1000 if hwmon else 0
    vram_c = read_int(os.path.join(hwmon, "temp3_input")) // 1000 if hwmon else 0
    fan_rpm = read_int(os.path.join(hwmon, "fan1_input")) if hwmon else 0
    pwm_val = read_int(os.path.join(hwmon, "pwm1")) if hwmon else 0
    pwm_en = read_int(os.path.join(hwmon, "pwm1_enable"), 2) if hwmon else 2
    pwm_pct = round(pwm_val * 100 / 255) if pwm_val else 0
    power_avg_w = read_int(os.path.join(hwmon, "power1_average")) // 1_000_000 if hwmon else 0
    power_cap_w = read_int(os.path.join(hwmon, "power1_cap")) // 1_000_000 if hwmon else 0
    daemon = is_daemon_active()
    can_write = bool(hwmon and os.access(os.path.join(hwmon, "pwm1"), os.W_OK))

    if daemon:
        fan_mode = "daemon"
    elif pwm_en == 2:
        fan_mode = "auto"
    else:
        fan_mode = "manual"

    return {
        "ok": True,
        "edge_c": edge_c,
        "junc_c": junc_c,
        "vram_c": vram_c,
        "fan_rpm": fan_rpm,
        "pwm_pct": pwm_pct,
        "pwm_enable": pwm_en,
        "fan_mode": fan_mode,
        "daemon_active": daemon,
        "power_avg_w": power_avg_w,
        "power_cap_w": power_cap_w,
        "can_write_pwm": can_write,
    }


def run_cmd(cmd: list[str], timeout: float = 10.0) -> Tuple[bool, str]:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        out = (res.stdout + "\n" + res.stderr).strip()
        return res.returncode == 0, out
    except Exception as exc:
        return False, str(exc)


class ControlHandler(BaseHTTPRequestHandler):
    def _cors_headers(self) -> None:
        origin = self.headers.get("Origin", "")
        if origin.startswith(("http://127.0.0.1:", "http://localhost:", "http://100.102.224.36:", "http://clemi-pc")):
            self.send_header("Access-Control-Allow-Origin", origin)
        else:
            self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:3001")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, code: int, data: dict) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self._cors_headers()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        if self.path in ("/", "/status"):
            self._send_json(200, get_status())
        else:
            self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(min(length, 4096)) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json(400, {"ok": False, "error": "Invalid JSON"})
            return

        with LOCK:
            if self.path == "/power":
                watts = body.get("watts")
                if not isinstance(watts, int) or watts < 138 or watts > 230:
                    self._send_json(400, {"ok": False, "error": "watts must be 138..230"})
                    return
                ok, out = run_cmd(["lact", "cli", "power-limit", "set", str(watts)])
                status = get_status()
                status["ok"] = ok
                if not ok:
                    status["error"] = out
                self._send_json(200 if ok else 500, status)
                return

            if self.path == "/fan":
                preset = body.get("preset")
                percent = body.get("percent")
                if preset == "daemon":
                    ok, out = start_curve_thread()
                elif preset == "daemon-stop":
                    stop_curve_thread()
                    ok, out = run_cmd([FAN_SCRIPT, "auto"])
                elif isinstance(preset, str) and preset in VALID_FAN_PRESETS:
                    stop_curve_thread()
                    ok, out = run_cmd([FAN_SCRIPT, preset])
                elif isinstance(percent, int) and 15 <= percent <= 100:
                    stop_curve_thread()
                    ok, out = run_cmd([FAN_SCRIPT, "set-fan", str(percent)])
                else:
                    self._send_json(400, {"ok": False, "error": "Invalid fan preset or percent (15..100)"})
                    return
                status = get_status()
                status["ok"] = ok
                if not ok:
                    status["error"] = out
                self._send_json(200 if ok else 500, status)
                return

            if self.path == "/profile":
                prof = body.get("profile")
                if prof == "daily":
                    stop_curve_thread()
                    ok, out = run_cmd([DAILY_SCRIPT, "auto"])
                elif prof == "opencode":
                    ok1, out1 = run_cmd(["lact", "cli", "power-limit", "set", "230"])
                    ok2, out2 = start_curve_thread()
                    ok = ok1 and ok2
                    out = "\n".join(x for x in (out1, out2) if x)
                elif prof == "performance":
                    stop_curve_thread()
                    ok, out = run_cmd([PERF_SCRIPT, "performance"])
                else:
                    self._send_json(400, {"ok": False, "error": "Invalid profile"})
                    return
                status = get_status()
                status["ok"] = ok
                if not ok:
                    status["error"] = out
                self._send_json(200 if ok else 500, status)
                return

        self._send_json(404, {"ok": False, "error": "Not found"})

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8086)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), ControlHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
