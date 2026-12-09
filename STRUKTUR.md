# 🗺️ Projekt- & Verzeichnisstruktur des LLM-Ökosystems

> **System:** AMD Radeon PRO W7800 (48 GB VRAM) | 64 GB RAM | 36 GB Swap | Ubuntu Linux  
> **Architektur-Standard:** Modulare 4-Säulen-Struktur (abgestimmt auf das [`NAS`-Projekt](file:///home/clemi/Projekte/NAS))  
> **Stand:** 9. Dezember 2026 (Repo-Konsolidierung: Root-Repo `llm-workspace`, Cad + n8n in `llm-optimierungen`)

---

## 🏛️ Das 4-Säulen-Prinzip (NAS-Standard)

Jedes Unterprojekt im LLM-Workspace ist eigenständig gekapselt und folgt intern einer einheitlichen Struktur:

| Säule | Verzeichnis | Zweck & Konvention |
| :--- | :--- | :--- |
| **1. Konfigurationen** | `configs/` | Service-Definitionen, Systemd-Units, YAML-/JSON-Templates, Environment-Presets |
| **2. Dokumentation** | `docs/` | Spezifische Leitfäden, Handbücher, Sicherheitsregeln, Node-Erklärungen, API-Docs |
| **3. Betrieb / Runtime** | `scripts/` | Tägliche Befehle (Start, Stop, Restart, Status, Bereinigung, Hotkey-Diktat) |
| **4. Einrichtung** | `setup/` | Nummerierte, reproduzierbare Installationsskripte (`01-...`, `02-...`) |
| **Einstiegspunkt** | `README.md` | Schnelle Übersicht, Port-Matrix, Architekturdiagramm und Quickstart-Befehle |

---

## 📦 Versionierung & Repos (Stand 9. Dezember 2026)

| Repo | Ziel | Inhalt |
| :--- | :--- | :--- |
| **`llm-workspace`** (Root, öffentlich) | `github.com/globalx-prog/llm-workspace` | Grundlage: Root-MDs (`README`, `STRUKTUR`, `TODO_IDEEN`, `PROJEKTIDEEN`, `MODELLWAHL`), `docs/`-Symlink-Farm, `scripts/`, Root-`opencode.json`, `.opencode/agents`, `.vscode`, **`ki-cockpit/`** |
| **`agent-cli`** | `github.com/globalx-prog/agent-cli` | Multi-Agent-Ökosystem, Launcher, Rollen (Backup zusätzlich `projects/remote-backup.git`) |
| **`llm-optimierungen`** | `github.com/globalx-prog/llm-optimierungen` | Tuning, Modelfiles, Benchmarks **+ Teilprojekte `3d-cad-studio/` und `n8n-automation/`** (seit 09.12.) |
| **`ollama-zugriff`** | `github.com/globalx-prog/ollama-zugriff` | Open WebUI, SearXNG, Cloudflare-Tunnel |
| **`image-video-setup`** | `github.com/globalx-prog/image-video-setup` | ComfyUI Studio (Bild- & Video-KI) |
| **`digital-twin-memory`** | `github.com/globalx-prog/digital-twin-memory` | Obsidian-Vault, MCP-Gedächtnis |
| Upstream-Clones (bleiben) | `Niko1221/Strata`, `ggml-org/llama.cpp`, `TiniLLM/ollama-token-monitor` | Fremd-Projekte, nur lokal |

**Nicht versioniert (bewusst):** `Strata-data/` (151 GB Gewichte), `.opencode/node_modules`, `ki-cockpit/dockge/data/` (Dockge-Auth), `ki-cockpit/stacks/` (Laufzeit-Symlink-Farm), `n8n-automation/data` + `files` (Credentials!), `3d-cad-studio/output` — alle via `.gitignore` ausgeschlossen.  
**Migrations-Shims (09.12.):** Top-Level-Symlinks `3d-cad-studio` → und `n8n-automation` → `llm-optimierungen/…` halten alte absolute Pfade kompatibel.

---

## 🌳 Vollständiger Verzeichnisbaum

```text
/home/clemi/Projekte/LLM/
├── README.md                                # Zentrales Dashboard & Systemübersicht
├── STRUKTUR.md                              # Dieses Dokument (Verzeichnis- & Architekturreferenz)
│
├── docs/                                    # 📚 Zentrale Handbücher & Dokumentationsübersicht (Symlinks)
│   ├── README.md                            # 🧭 Thematischer Index & Schnellnavigation
│   ├── 00_...                               # 🗺️ 00a-c: Architektur, Landkarten & Scratch-Setup
│   ├── 01_...                               # ⚡ 01a-g: Hardware, VRAM, Kühlung & Swap-Tuning
│   ├── 02_...                               # 🧠 02a-l: LLM-Modelle, Benchmarks, Tuning & Vergleiche
│   ├── 03_...                               # 🤖 03a-e: Agenten-CLI, Coding-Assistenten, Gedächtnis & Workflows
│   ├── 04_...                               # 🎨 04a-e: Bild- & Video-KI (ComfyUI / Wan / MiniMax)
│   └── 05_...                               # 🌐 05a-e: Docker, WebUI, Cloudflare-Tunnel & Spracheingabe
│
├── image-video-setup/                       # 🎨 ComfyUI Studio (Bild- & Video-KI)
│   ├── README.md                            # Studio-Übersicht & tägliche Befehle
│   ├── configs/                             # Konfigurationen & Dienstvorlagen
│   │   ├── comfyui.service                  # Systemd-User-Dienstvorlage
│   │   └── docker/                          # Archivierte / alternative Docker-Setups
│   ├── docs/                                # Anleitungen & technische Leitfäden
│   │   ├── handbuch-bild-und-video-ki.md    # Das Gesamthandbuch für Bild- & Videoerstellung
│   │   ├── sicherheitsguide-ollama-comfyui.md # Forensische Crash-Analyse & 60s-Watchdog
│   │   ├── speicher-und-workflow-guide.md   # MiniMax H3 vs. Wan 2.2, Auflösungen & Swap
│   │   ├── bild-und-video-benchmark.md      # Detaillierte Benchmarks & Speed-Quality-Tradeoff
│   │   ├── nodes-und-workflows.md           # Praxiserprobte Nodes (Sharpen, Combine, RMBG)
│   │   ├── anleitung-audio-in-wan.md        # Audio-Muxing via VHS_VideoCombine
│   │   └── anleitung-kurzfilm-maus-minimax.md # 15s Storyboard & Prompting-Leitfaden
│   ├── scripts/                             # Laufzeit-Befehle
│   │   ├── start_comfyui.sh                 # Nativer Start mit ROCm 6.4 & VRAM-Reservierung
│   │   ├── restart_comfyui.sh               # Smart-Restart mit VRAM-Freigabe & Live-Logs
│   │   └── free_vram.sh                     # 1-Klick Speicherbereiniger (VRAM + RAM + Swap)
│   ├── setup/                               # Nummerierte Installationsskripte
│   │   ├── 01-install-comfyui-native.sh     # Basis-Installation (uv venv, PyTorch ROCm)
│   │   ├── 02-apply-amd-gpu-fixes.sh        # amdgpu Watchdog-Patch (60s Timeout)
│   │   ├── 03-setup-memory-and-swap-protection.sh # sysctl RAM-Reserve & Swap-Schutz
│   │   ├── 04-download-wan2.2-models.sh     # Wan 2.2 Model-Downloader
│   │   └── 05-download-flux2-models.sh      # FLUX.2 Dev Model-Downloader
│   ├── ComfyUI/                             # Nativer ComfyUI Core & Custom Nodes
│   ├── comfy_env/                           # Isolierte Python 3.12 Virtualenv
│   ├── comfy_data/                          # Persistente Generierungsdaten
│   ├── start_comfyui.sh -> scripts/start_comfyui.sh     # Symlink für systemd
│   ├── restart_comfyui.sh -> scripts/restart_comfyui.sh # Symlink
│   └── free_vram.sh -> scripts/free_vram.sh             # Symlink
│
├── ollama-zugriff/                          # 🌐 Web-Stack & Remote-Zugriff
│   ├── README.md                            # Stack-Übersicht & Status
│   ├── open-webui/                          # Open WebUI (Port 3000 -> 8080)
│   │   ├── docker-compose.yml
│   │   └── .env.example
│   ├── searxng/                             # SearXNG Websuche (Port 8081 -> 8080)
│   │   ├── docker-compose.yml
│   │   ├── .env.example
│   │   └── config/settings.yml
│   ├── tunnel/                              # Cloudflare Zero Trust Connector
│   │   ├── docker-compose.yml
│   │   └── .env.example
│   ├── docs/                                # Dokumentation
│   │   └── cloudflare-tunnel-und-sicherheit.md # Härtung, Limits, Verifikation & Rollback
│   ├── scripts/                             # Steuerungs-Befehle
│   │   ├── status.sh                        # Status aller Container & Bindings
│   │   └── restart.sh                       # Reibungsloser Stack-Neustart
│   └── setup/                               # Installationsskripte
│       ├── 01-create-network.sh             # ai-network Bridge erstellen
│       └── 02-deploy-stack.sh               # Gesamten Stack starten
│
├── llm-optimierungen/                       # ⚙️ LLM-Tuning, Modelfiles & Proxy
│   ├── README.md                            # Funktionsübersicht & Status
│   ├── configs/                             # Konfigurationsdateien
│   │   ├── 99-ollama-memory.conf            # Systemd Memory Limits
│   │   ├── daemon.json                      # Docker Daemon Tuning
│   │   ├── ollama.service                   # Ollama Service Override
│   │   ├── llama-swap.service               # llama-swap Service Unit
│   │   └── llama-swap/config.yaml           # ⚠️ VERALTET – kanonisch: llm-optimierungen/llm-speedup/config.yaml
│   ├── modelfiles/                          # Ollama-Neben-Portfolio (nur 3 aktiv)
│   │   ├── Modelfile.qwen3-coder-speed      # Coding Driver (30B-A3B MoE Q4_K_M, 262k nativ)
│   │   ├── Modelfile.qwen2.5vl-7b           # Vision/OCR (7B Q4_K_M)
│   │   ├── Modelfile.llama3.3-70b-abliterated-speed  # Unzensiert (70B IQ4_XS)
│   │   └── archiv/                          # 27 historische Modelfiles (qwen3.8-*, next80b,
│   │                                        #   inkling/caveling, artemis, …) – Vorlage, nicht aktiv
│   ├── docs/                                # Spezial-Anleitungen
│   │   ├── git-hooks-anleitung.md           # Commit-Msg, Linter & Secret-Scanning
│   │   ├── kontext-und-speicher-strategien.md# KV-Cache-Berechnung & Limits
│   │   ├── aktuell-installierte-modelle.md  # Modellübersicht & VRAM-Matrix
│   │   ├── vergleichsmatrix_portfolio_2026.csv # Kanonische Modell-/Messmatrix
│   │   ├── BENCHMARK_RESULTS.md             # W7800-Messwerte (Prefill/Decode)
│   │   ├── vram-und-modell-leitfaden.md     # 41-GiB Stabilitätsleitfaden
│   │   └── weitere-schritte-roadmap.md      # mcpo, openclaw & Benchmark-Roadmap
│   ├── scripts/                             # Symlinks zu setup/ für Rückwärtskompatibilität
│   ├── setup/                               # Nummerierte Setup-Skripte
│   │   ├── 01-apply-ollama-oom-fix.sh       # 32 GB Swapfile & Systemd OOM Protection
│   │   ├── 02-setup-llama-swap.sh           # llama-swap Vorbereitung & Start
│   │   ├── 03-setup-pre-commit.sh           # Lokale Git Pre-Commit Hooks
│   │   └── 04-setup-global-hooks.sh         # Systemweite globale Git Hooks
│   ├── docker-compose.llama-swap.yml        # llama-proxy Container Definition
│   │
│   └── spracheingabe-setup/                 # 🎙️ Spracheingabe & Diktat
│       ├── README.md                        # Architektur & Schnellstart
│       ├── docker-compose.yml               # speaches faster-whisper (CPU INT8) & Piper-TTS
│       ├── docs/                            # Ausführliche Dokumentation
│       │   └── spracheingabe-anleitung.md   # GNOME Wayland Integration & Open WebUI Audio
│       ├── scripts/                         # Ausführbare Skripte
│       │   ├── dictate_wayland.sh           # Push-to-Talk Diktat (Super + V)
│       │   └── test_stt.sh                  # Mikrofon- & API-Diagnosetest
│       └── setup/                           # Einrichtungs-Skripte
│           └── 01-install-audio-deps.sh     # Systempakete (wtype, wl-clipboard, jq)
│
│   ├── 3d-cad-studio/                       # 🎨 3D- & CAD-Hub (seit 09.12. Teilprojekt)
│   │   ├── docker-compose.yml               # OpenSCAD-Studio + Three.js-Viewer (Port 3005)
│   │   ├── blender-studio/                  # Browser-Blender + BlenderMCP (Port 3006/:9876, On-Demand)
│   │   └── configs/ · docs/ · scripts/ · setup/
│   │
│   └── n8n-automation/                      # 🔁 n8n Workflow-Studio (seit 09.12. Teilprojekt)
│       ├── docker-compose.yml               # Port 5678; data/ + files/ sind gitigoriert (Credentials!)
│       ├── configs/workflows/               # 01 SearXNG-Recherche, 02 VRAM-sichere ComfyUI-Pipeline,
│       │                                    #   03 Gedächtnis & Obsidian-Vault
│       └── docs/ · scripts/ · setup/
│
├── agent-cli/                               # 🤖 Lokales Multi-Agent-Ökosystem & CLI (W7800 48 GB)
│   ├── README.md                            # Übersicht, Schnellstart & Antigravity-Funktionsvergleich
│   ├── configs/                             # OpenCode (opencode.json), Goose, Subagenten & MCP
│   │   ├── opencode.json                    # OpenCode Konfiguration & Berechtigungen
│   │   ├── goose-config.yaml                # Goose Orchestrator Konfiguration
│   │   ├── mcp-servers.json                 # Standardisierte MCP Server Konfiguration
│   │   ├── tailscale-remote.env             # Tailscale Remote CLI Endpunkte
│   │   └── agents/                          # planner.md, coder.md, reviewer.md, tester.md
│   ├── docs/                                # Ausführliche Architektur- & Vergleichsdokumentation
│   │   ├── 01_ARCHITEKTUR_UND_TOOL_INTERAKTION.md # Detaillierte Mermaid-Diagramme & Interaktion
│   │   ├── 02_HARDWARE_UND_VRAM_STRATEGIE_W7800.md # W7800 48 GB VRAM & ROCm Inferenz
│   │   ├── 03_VERGLEICH_ANTIGRAVITY_VS_LOCAL_STACK.md # Feature-Matrix: Antigravity vs Local Stack
│   │   ├── 04_NETZWERK_TAILSCALE_CLOUDFLARE_DATENSCHUTZ.md # Zero-Egress, WireGuard Mesh & Cloudflare
│   │   └── 05_WORKTREE_UND_MULTI_AGENTEN_WORKFLOW.md # Git Worktree Isolierung für Subagents
│   ├── scripts/                             # Tägliche Betriebs-Skripte
│   │   ├── start_agent_session.sh           # Interaktiver Launcher (OpenCode / Goose / Tmux)
│   │   ├── setup_worktrees.sh               # Initialisierung isolierter Git-Worktrees
│   │   ├── status.sh                        # Status-Dashboard (VRAM, Ports, Ollama)
│   │   ├── free_agent_vram.sh               # VRAM Flush für Modellwechsel
│   │   └── mcp_searxng_bridge.py            # Privater MCP-Server für lokale SearXNG-Suche
│   ├── setup/                               # Nummerierte Installations-Skripte
│   │   ├── 01-install-cli-tools.sh          # OpenCode & Goose Installation
│   │   ├── 02-install-mcp-playwright.sh     # Playwright MCP & Chromium Setup
│   │   ├── 03-link-agent-configs.sh         # Verlinkung nach ~/.config/opencode
│   │   └── 04-verify-amd-rocm-inference.sh  # AMD Hardware- & Inferenzprüfung
│   └── worktrees/                           # Isolierte Git-Zweige (coding, testing, review)
│
├── Strata/                                   # 🧨 Strata HIP (Qwen3.8-Flash-Next 125B, OpenAI-kompatibler Server auf Port 8080)
│   ├── app/                                   # Electron-Host & Inferenz-App
│   └── docs/                                  # Upstream-Dokumentation des Strata-Clients
│
├── Strata-data/                              # 📦 Modelle, Packs & Draft-Gewichte für Strata
│   ├── models/                                # GGUF-Hauptmodelle (IQ4_XS)
│   └── dflash2/                               # DFlash2-Speculative-Draft-Modell
│
├── cloudflare/                                # 🌐 Gehärteter Docker-Stack: Open WebUI + SearXNG + Cloudflare-Tunnel
│   ├── open-webui/ · searxng/ · tunnel/       # Stack-Bauteile
│   ├── scripts/ · setup/ · docs/               # Betrieb, Einrichtung & Anleitungen
│   └── README.md                               # Übersicht & Sicherheitsregeln
│
├── digital-twin-memory/                       # 🧠 Digital Twin: Obsidian-3-Ebenen-Gehirn + MCP-Sprechstunde
│   ├── vault/                                   # Obsidian-Vault (01_fleeting / 02_literature / 03_permanent)
│   ├── configs/ · scripts/ · setup/ · docs/      # MCP-Server, Indizierung & Aufbau-Skripte
│   └── docker-compose.standalone.yml             # Eigenständiger Betrieb der Gedächtnis-Stacks
│
├── ollama-token-monitor/                       # 📈 `otop` – htop-artiger TUI-Monitor für t/s, VRAM & CPU von Ollama
│
├── ki-cockpit/                                 # 🎛️ Zentrales KI-Cockpit (Homepage + W7800 Live-Telemetrie + Docker-RO-Proxy)
│   ├── configs/ · scripts/ · setup/ · docs/      # 4-Säulen-Konfiguration & Live-sysfs-Telemetrie (0 MB VRAM)
│   └── docker-compose.yml                        # Port 3001 (127.0.0.1) + isoliertes cockpit-internal Netz
│
├── scripts/                                    # 🧰 Workspace-weite Betriebsskripte (GPU-Lüfter, Benchmarks, Diktat, Status)
│   ├── gpu-fan-control.sh · gpu-status.sh        # Lüfter-/Powersteuerung (Silent 200 W / Boost 230 W)
│   ├── benchmark-speeds.sh                       # Token-/Prefill-Messungen über alle Portfolio-Modelle
│   └── dictate_wayland.sh                        # Hotkey-Diktat (Whisper STT Port 8000)
│
└── llama.cpp/                               # 🦙 Upstream Source & GGUF CLI Tools
    └── (Git-Klon von ggml-org/llama.cpp für llama-bench, llama-cli & Quantisierung)
```

---

## 🔌 Netzwerk-, Port- & Dienst-Matrix

| Dienst / Container | Typ | Port | Host-Binding | Netzwerk | Authentifizierung / Zugriff |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Open WebUI** | Docker | `3000` (intern `8080`) | `127.0.0.1:3000` | `ai-network` | Cloudflare Zero Trust / Login erforderlich |
| **KI-Cockpit (`Homepage`)** | Docker | `3001` (intern `3000`) | `127.0.0.1:3001` | `ai-network` / `cockpit-internal` | Zentrale Live-Übersicht, W7800-VRAM & Docker-Status |
| **Cockpit Doku- & YAML-Reader** | Docker | `3002` | `127.0.0.1:3002` | `cockpit-internal` | Read-Only Browser-Viewer für alle Handbücher (`00–05`) & `.yml`-Dateien |
| **W7800 Auto-VRAM-Arbiter** | Docker | `3003` | `127.0.0.1:3003` | `ai-network` / `cockpit-internal` | Engine-übergreifender 41-GiB-Wächter & 1-Klick-VRAM-Schaltzentrale |
| **Memory- & Vault-Studio** | Docker | `3004` | `127.0.0.1:3004` | `ai-network` / `cockpit-internal` | Interaktive Pflege von `agent_memory.db` (`MEMORY.md`) & 3-Ebenen-Obsidian-Vault |
| **3D- & CAD-Hub (`OpenSCAD` + Three.js)** | Docker | `3005` | `127.0.0.1:3005` | `ai-network` | Parametrisches `.stl`-CAD, KI-Generator & `.stl`/`.glb` 3D-Orbit-Viewer |
| **Blender Web-Studio (`BlenderMCP`)** | Docker (On-Demand) | `3006` / `9876` | `127.0.0.1:3006` | `ai-network` | Browser-Blender + Socket-Bridge `:9876` (bei Bedarf in `Dockge :5001` starten) |
| **Dockge Stack-Manager** | Docker | `5001` | `127.0.0.1:5001` | `ai-network` | Zentrale Container-Steuerung & Live-`docker-compose.yml`-Editor |
| **n8n Workflow-Studio** | Docker | `5678` | `127.0.0.1:5678` | `ai-network` | Visuelle Multi-Modal-Pipelines (LLM + Whisper + ComfyUI + Dateien + Obsidian) |
| **SearXNG** | Docker | `8081` (intern `8080`) | `127.0.0.1:8081` | `ai-network` | Nur lokal / MCP-Bridge `mcp_searxng_bridge.py` |
| **cloudflared** | Docker | - | Outbound QUIC | `ai-network` | Cloudflare Edge Token |
| **Whisper STT** | Docker | `8000` | `127.0.0.1:8000` | `ai-network` | Lokal & Docker DNS `whisper-stt` (Keine Auth) |
| **Piper TTS** | Docker | `10200` | `127.0.0.1:10200`| `ai-network` | Wyoming-Protokoll lokal |
| **ComfyUI** | Nativ (Host) | `8188` | `0.0.0.0:8188` | Host / LAN | Localhost & Tailscale (`100.x.y.z:8188`) |
| **Ollama** | Nativ (Host) | `11434` | Tailscale IP | Host / LAN | Tailscale (`100.x.y.z:11434`) |
| **Strata HIP** | Nativ (Host, HIP/ROCm) | `8080` | `127.0.0.1` | Host | Lokal & Tailscale SSH (Modus `6`, 125B) |
| **llama-speedup (Speculative)** | Nativ (Host) | `5002` | `127.0.0.1` | Host | Lokal & Tailscale SSH (Modus `7`, 70B) |
| **mcpo-Gateway (OpenAPI-Tools)** | Nativ (Host) | `9000` | `127.0.0.1` | Host | Lokal, MCP-Adapter für OpenAPI-Server |
| **OpenCode Web-Server** | Nativ (Host) | `4096` | `127.0.0.1` | Host | Lokal / Tailscale (`:4096`) |
| **Mermaid-Render-Sidecar** | Nativ (Host) | `4097` | `127.0.0.1` | Host | Nur lokal (agent-cli Sidecar 7) |
| **App-Preview (Vite/HTTP)** | Nativ (Host) | `8090` | `127.0.0.1` | Host | Standard-Testport für Web-Previews |
| **OpenCode / Goose CLI** | Nativ (Host) | - | Stdio / Tmux | Host / Tailscale | Lokales Terminal oder Tailscale SSH |

---

## 🛡️ Stabilitäts- & Schutzregeln für Workstations

1. **Die 41-GiB-Grenze (VRAM-Schutz):**
   * Die AMD W7800 bietet netto ca. **45,0 GiB VRAM**.
   * Mindestens **4,0 GiB VRAM** müssen stets für den Linux-Desktop (GNOME Shell, Wayland Compositor) frei bleiben.
   * Modellgewichte + Kontext-Cache dürfen zusammen **41,0 GiB nicht überschreiten**, um AMD SDMA-Timeouts und Kernel-Freezes zu verhindern.
2. **Kollisionsvermeidung:**
   * Vor dem Start großer ComfyUI-Video-Workflows (Wan 2.2 / MiniMax H3) muss der VRAM freigeräumt werden (`./image-video-setup/scripts/free_vram.sh`), um parallele Ollama-Modell-Kollisionen zu vermeiden.
3. **Abwärtskompatibilität:**
   * Der Systemd-User-Service `comfyui.service` und Desktop-Tastenkombinationen (`Super + V`) greifen über stabile Pfade bzw. Symlinks zu. Keine Pfadänderung bricht bestehende Desktop-Integrationen.
