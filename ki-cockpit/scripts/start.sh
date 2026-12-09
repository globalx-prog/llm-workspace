#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starte KI-Cockpit (:3001/:3002) & Dockge (:5001)..."
docker compose up -d

if systemctl --user list-unit-files w7800-control.service >/dev/null 2>&1 && systemctl --user list-unit-files w7800-control.service | grep -q w7800-control.service; then
    systemctl --user start w7800-control.service
    echo "🎛️  W7800 Control-API aktiv (systemd --user: w7800-control.service, 127.0.0.1:8086)."
else
    CTRL_PID_FILE="/tmp/w7800-control.pid"
    if [ -f "$CTRL_PID_FILE" ] && kill -0 "$(cat "$CTRL_PID_FILE" 2>/dev/null)" 2>/dev/null; then
        echo "ℹ️  W7800 Control-API läuft bereits (PID $(cat "$CTRL_PID_FILE"))."
    else
        nohup python3 "$SCRIPT_DIR/scripts/w7800-control.py" --host 127.0.0.1 --port 8086 >/tmp/w7800-control.log 2>&1 &
        echo $! > "$CTRL_PID_FILE"
        echo "🎛️  W7800 Control-API gestartet (127.0.0.1:8086, PID $!)."
    fi
fi

docker compose -f "$SCRIPT_DIR/dockge/docker-compose.yml" up -d
echo "✅ KI-Cockpit: http://127.0.0.1:3001 | Dockge: http://127.0.0.1:5001"
