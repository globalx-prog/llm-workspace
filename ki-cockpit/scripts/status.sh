#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "=================================================================="
echo "🎛️ KI-COCKPIT (:3001) · DOKU (:3002) · DOCKGE (:5001) STATUS"
echo "=================================================================="
docker compose ps
echo ""
docker compose -f "$SCRIPT_DIR/dockge/docker-compose.yml" ps
echo ""
echo "📡 Live-Telemetrie-Test (w7800-telemetry):"
docker exec w7800-telemetry wget -qO- http://127.0.0.1:8085/status 2>/dev/null || echo "Nicht aktiv"
echo ""
echo "=================================================================="
