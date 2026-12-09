#!/usr/bin/env bash
# Startet Strata HIP (unsloth-UD-IQ4_XS) mit korrektem .venv Python auf Port 8080
set -euo pipefail

export PATH="/opt/rocm/bin:$HOME/.local/bin:$PATH"
export HSA_ENABLE_SDMA=0
export STRATA_PYTHON="/home/clemi/Projekte/LLM/Strata/terminal/.venv/bin/python"

STRATA_BIN="/home/clemi/Projekte/LLM/Strata/terminal/bin/strata"
DEFAULT_PROFILE="/home/clemi/Projekte/LLM/Strata/terminal/strata-unsloth-ud-iq4_xs.json"
PROFILE="${1:-$DEFAULT_PROFILE}"
PORT="${2:-8080}"

if [ ! -f "$PROFILE" ]; then
    echo "Fehler: Strata-Profil nicht gefunden: $PROFILE"
    exit 1
fi

echo "Starte Strata HIP Server auf Port ${PORT} mit Profil $(basename "$PROFILE")..."
if command -v systemd-run >/dev/null 2>&1; then
    exec systemd-run --user --collect -p LimitRTTIME=infinity --setenv=STRATA_PYTHON="$STRATA_PYTHON" --setenv=HSA_ENABLE_SDMA=0 --setenv=PATH="$PATH" -- "$STRATA_BIN" serve --profile "$PROFILE" --port "$PORT"
else
    exec "$STRATA_BIN" serve --profile "$PROFILE" --port "$PORT"
fi
