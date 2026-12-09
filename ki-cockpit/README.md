# 🎛️ KI-Cockpit (`Homepage` + W7800 Live-Telemetrie)

> **Zweck:** Zentrales Echtzeit-Dashboard für alle lokalen KI-Engines, Modi `1–8`, MCP-Tools, Container-Zustände und AMD Radeon PRO W7800 (48 GB) Hardware-Werte.  
> **Port:** `http://127.0.0.1:3001` (`0 MB` GPU-VRAM)  
> **Architektur-Standard:** 4-Säulen-Struktur (`configs/`, `docs/`, `scripts/`, `setup/`)

---

## 🏛️ Sicherheits- & Container-Architektur

```text
Browser (127.0.0.1:3001)
   │
   ▼
[ ki-cockpit (Homepage) ]
   ├──► ai-network ──────────► Live Health-Checks (Open WebUI, mcpo, SearXNG, Ollama, Strata, ComfyUI)
   └──► cockpit-internal (isoliert, kein Internet!)
          ├──► cockpit-docker-proxy (Read-Only Socket: CONTAINERS=1, POST=0)
          └──► w7800-telemetry      (Read-Only /sys + Ollama API -> 0 MB VRAM!)
```

---

## ⚡ Schnellbefehle

| Aktion | Befehl |
| :--- | :--- |
| **Erstinstallation / Start** | `./setup/01-deploy-cockpit.sh` oder `./scripts/start.sh` |
| **Status & Telemetrie prüfen** | `./scripts/status.sh` |
| **Neustart nach Config-Änderung** | `./scripts/restart.sh` *(YAML-Änderungen lädt Homepage meist sofort live!)* |
| **Stoppen** | `./scripts/stop.sh` |

Ausführliche Details und Erweiterungs-Anleitung: [`docs/handbuch-ki-cockpit.md`](docs/handbuch-ki-cockpit.md)
