# 🧠 Lokales KI- & LLM-Ökosystem (AMD Radeon Pro W7800 48 GB)

> **Hardware:** AMD Radeon PRO W7800 (48 GB GDDR6 VRAM, Netto ~45,0 GiB) | 64 GB System-RAM | 36 GB NVMe-Swap | Ubuntu Linux (ROCm 6.4 nativ)  
> **Ziel:** Maximal performante und 100 % stabile lokale KI-Workstation für Sprachmodelle (LLMs), Bild- & Video-Generierung, Agenten-Tools und systemweites Diktat.

---

## 🏛️ System- & Service-Architektur

```text
                                [ CLIENTS / MOBIL ]
                                         │
                    ┌────────────────────┴────────────────────┐
                    ▼                                         ▼
          Cloudflare Zero Trust                       Tailscale VPN
        (openwebui.deine-domain.de)                (100.x.y.z Tailnet)
                    │                                         │
             (QUIC Outbound)                           (WireGuard VPN)
                    ▼                                         ▼
            cloudflared (Docker)                      clemi-pc (Host)
                    │                                         │
  ══════════════════╪═════════════════════════════════════════╪══════════════════════
                    │ Docker-Netzwerk: ai-network             │
                    ▼                                         ▼
             open-webui ───────────────────────────────► ollama serve (Host)
          (Port 3000 / 8080)                            (Port 11434 / ROCm)
                    │                                         │
                    ├──► searxng (Port 8081)                  ├── qwen3-coder-speed (30B MoE)
                    ├──► whisper-stt (Port 8000)              ├── qwen3_coder14b_16K (14B)
                    │                                         ├── qwen2.5vl:7b · bge-m3
                    └──► ComfyUI (Host: Port 8188)            └── llama3.3-70b-abliterated-speed
                         (ROCm nativ / 48 GB VRAM)            + Strata-Proxy :8080 (Modi 1/2/5:
                         + llama-speedup :5002 (70B spec)       qwen4 · inkling · flash-next)
```

---

## 📁 Projekt- & Ordner-Struktur (NAS-Standard)

Jedes Unterprojekt ist modular aufgebaut und folgt intern der einheitlichen **NAS-Binnenstruktur** (`configs/`, `docs/`, `scripts/`, `setup/`):

```text
LLM/
├── README.md                    # Zentrales Dashboard & Systemübersicht
├── KOMPAKT_SPICKZETTEL_UND_USE_CASES.md # ⚡ 1-Seiten-Spickzettel, Laptop-Remote-Guide & 10 OpenCode Use-Cases
├── GESAMTDOKU_SETUP_VON_SCRATCH.md # 🏗️ Schritt-für-Schritt Gesamtdoku für kompletten Neuaufbau (Phase 0–7)
├── SYSTEM_LANDKARTE_UND_TOOL_MATRIX.md # 🗺️ Grafische Gesamt-Landkarte aller umgesetzten & möglichen Tools
├── STRUKTUR.md                  # Ausführliche Verzeichnis- & Architekturreferenz
├── docs/                        # 📚 Zentrale Handbücher & Dokumentationsübersicht (Symlinks)
│   ├── README.md                # 🧭 Thematischer Index & Schnellnavigation
│   ├── 00_...                   # 🗺️ 00a-c: Architektur, Landkarten & Scratch-Setup
│   ├── 01_...                   # ⚡ 01a-g: Hardware, VRAM, Kühlung & Swap-Tuning
│   ├── 02_...                   # 🧠 02a-l: LLM-Modelle, Benchmarks, Tuning & Vergleiche
│   ├── 03_...                   # 🤖 03a-e: Agenten-CLI, Coding-Assistenten, Gedächtnis & Workflows
│   ├── 04_...                   # 🎨 04a-e: Bild- & Video-KI (ComfyUI / Wan / MiniMax)
│   └── 05_...                   # 🌐 05a-e: Docker, WebUI, Cloudflare-Tunnel & Spracheingabe
│
├── image-video-setup/           # 🎨 ComfyUI Studio (Bild- & Videogenerierung)
│   ├── README.md
│   ├── configs/                 # comfyui.service (Systemd-Vorlage)
│   ├── docs/                    # Gesamthandbuch, Speicher-Guide, Nodes, Prompts
│   ├── scripts/                 # start_comfyui.sh, restart_comfyui.sh, free_vram.sh
│   ├── setup/                   # 01-install..., 02-amd-fixes..., 03-swap..., 04/05-download...
│   └── ComfyUI/                 # Nativer ComfyUI Core + 300+ GB Modelle
│
├── ollama-zugriff/              # 🌐 Web-Stack & Remote-Zugriff
│   ├── README.md
│   ├── open-webui/              # Open WebUI Docker Compose (Port 3000)
│   ├── searxng/                 # SearXNG Private Search (Port 8081)
│   ├── tunnel/                  # Cloudflare Zero Trust Connector
│   ├── docs/                    # Cloudflare Tunnel Härtung & Rollback
│   ├── scripts/                 # status.sh, restart.sh
│   └── setup/                   # 01-create-network.sh, 02-deploy-stack.sh
│
├── llm-optimierungen/           # ⚙️ LLM-Tuning, Modelfiles, Speculative Proxy & Voice-Stack
│   ├── README.md
│   ├── llm-speedup/             # 🚀 Speculative Decoding Stack (Port 5002 / llama-swap)
│   ├── spracheingabe-setup/     # 🎙️ Spracheingabe & Diktat (Whisper STT CPU Port 8000 & Piper TTS)
│   ├── configs/                 # Systemd-Overrides, llama-swap config, daemon.json
│   ├── modelfiles/              # Eigene Ollama Modelfiles (qwen3, hermes, artemis)
│   ├── docs/                    # Git-Hooks, Kontext- & Speicher-Strategien, Benchmarks
│   ├── scripts/                 # GPU-Modi, Speedup-Steuerung, Wayland-Diktat
│   └── setup/                   # 01-oom-fix, 02-llama-swap, 03-pre-commit, 04-hooks
│
├── agent-cli/                   # 🤖 Lokales Multi-Agent-Ökosystem, Gedächtnis & 8 Sidecars (W7800 48 GB)
│   ├── README.md                            # Dashboard, Antigravity-Funktionsvergleich & Schnellstart
│   ├── configs/                             # opencode.json, MEMORY.md, agent_memory.db, Goose & Subagenten
│   ├── docs/                                # Handbücher 01 bis 10 (Architektur, Workflows, Gedächtnis, Sidecars)
│   ├── scripts/                             # start_agent_session.sh, sidecar_manager.sh, memory.sh, suche.sh
│   └── setup/                               # 01-install-cli, 02-mcp-playwright, 03-link-configs, 04-verify
│
├── ki-cockpit/                  # 🎛️ Zentrales Live-Cockpit (Homepage Port 3001 + W7800-VRAM-Wächter)
│   ├── README.md                            # Architektur & Schnellbefehle
│   ├── configs/                             # Homepage YAMLs & Read-Only W7800-Telemetrie
│   ├── docs/                                # Handbuch & Erweiterungs-Guide
│   ├── scripts/                             # start.sh, stop.sh, restart.sh, status.sh
│   └── setup/                               # 01-deploy-cockpit.sh
│
├── n8n-automation/              # 🔄 Visuelles Multi-Modal-Workflow-Studio (Port 5678, Zero-Telemetry)
│   ├── README.md                            # Interne KI-Adress-Matrix & Schnellstart
│   ├── configs/workflows/                   # Fertige lokale Workflow-Vorlagen (JSON)
│   ├── files/                               # Lokaler Austausch-Ordner (inbox/ & outbox/)
│   ├── docs/ · scripts/ · setup/            # 4-Säulen-Dokumentation & Steuerung
│
├── 3d-cad-studio/               # 🧊 3D- & CAD-Hub (OpenSCAD :3005 + BlenderMCP :3006/:9876 + Hunyuan3D)
│   ├── README.md                            # Übersicht aller 3 lokalen 3D-Säulen
│   ├── configs/                             # OpenSCAD Three.js Hub & BlenderMCP Socket-Addon
│   ├── blender-studio/                      # On-Demand Web-Blender Stack für Dockge (:3006)
│   ├── output/                              # Erzeugte .stl, .scad, .png & .glb 3D-Modelle
│   ├── docs/ · scripts/ · setup/            # 4-Säulen-Handbuch & Setup
│
└── llama.cpp/                   # 🦙 Upstream llama.cpp Source & GGUF-Tools
```

---

## ⚡ Schnellstart & Wichtige Befehle

### 1. Speicherbereinigung & Dienst-Neustart:
```bash
# Sicheres Swap-Reclaim bei vollem Swap (schützt AMD ROCm vor Deadlocks):
sudo clearswap

# VRAM, RAM & SSD-Swap komplett befreien (All-in-One):
./image-video-setup/scripts/free_vram.sh

# ComfyUI sauber neustarten (inkl. VRAM-Reset):
./image-video-setup/scripts/restart_comfyui.sh

# Status aller Docker-Webdienste prüfen:
./ollama-zugriff/scripts/status.sh
```

### 2. Sprachmodelle steuern:
```bash
# Coding-Treiber starten:
ollama run qwen3-coder

# Aktuell im VRAM geladene Modelle prüfen:
ollama ps

# Modell gezielt entladen:
ollama stop qwen3-coder
```

### 3. Systemweites Diktat (GNOME / Wayland):
* **Tastenkombination:** `Super + V` (drücken ➔ sprechen ➔ loslassen)
* Verwendet: [`llm-optimierungen/spracheingabe-setup/scripts/dictate_wayland.sh`](llm-optimierungen/spracheingabe-setup/scripts/dictate_wayland.sh)
