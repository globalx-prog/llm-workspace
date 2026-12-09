#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "🛑 Stoppe KI-Cockpit..."
docker compose down

CTRL_PID_FILE="/tmp/w7800-control.pid"
if [ -f "$CTRL_PID_FILE" ]; then
    CTRL_PID="$(cat "$CTRL_PID_FILE" 2>/dev/null || true)"
    if [ -n "$CTRL_PID" ] && kill -0 "$CTRL_PID" 2>/dev/null; then
        kill "$CTRL_PID" 2>/dev/null || true
        echo "🛑 W7800 Control-API gestoppt (PID $CTRL_PID)."
    fi
    rm -f "$CTRL_PID_FILE"
fi

echo "✅ Gestoppt."
