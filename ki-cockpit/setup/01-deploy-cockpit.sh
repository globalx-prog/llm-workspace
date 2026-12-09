#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "🔧 Prüfe Docker-Netzwerk 'ai-network'..."
if ! docker network inspect ai-network >/dev/null 2>&1; then
    echo "➕ Erstelle Docker-Netzwerk 'ai-network'..."
    docker network create ai-network
fi

echo "🚀 Rolle KI-Cockpit aus..."
docker compose up -d
echo "✅ Fertig! Öffne http://127.0.0.1:3001 im Browser."
