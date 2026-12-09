# TODO & Ideen-Liste (Lokales KI-Setup W7800)

## 🔧 Setup & offene System-Aufgaben
- [ ] Strata-Engine (`Qwen3.8-Flash-Next`) auf aktuelle Version updaten (`./setup.sh --update` in `Strata/`)
- [x] Strata On-Demand-Proxy (`strata-proxy.service` mit 30-Min-Idle) via `install-strata-autostart.sh` aktivieren
- [ ] OpenWebUI VRAM-Entladen-Button (`openwebui_unload_vram_action.py`) unter Admin → Functions einfügen & aktivieren
- [x] `Qwen4-35B-A3B` (`Balanced`, `128k`, **91,90 t/s**) & `Inkling-2-Mini` (`SQ-20`, `128k`, **44,50 t/s**) in Strata installieren & benchmarken
- [x] Alte/doppelte Modelle (`caveling-2-mini-fast`, `mistral-large-123b`, `qwen3.8-27b`, `qwen4:35b-a3b` Ollama-Duplikat) löschen
- [ ] Optional SSD weiter aufräumen: `ollama rm qwen3_coder14b_16K:latest llama3.3-70b-abliterated-speed:latest`
- [x] `opencode.json` bereinigen und auf `strata/qwen4-35b-a3b`, `strata/inkling-2-mini` & `strata/strata` umstellen

## 🧊 3D-Generierung & CAD
- [x] **Hunyuan3D 2.1 in ComfyUI** — Native ROCm Core-Workflows (`04_3d_hunyuan3d_glb`), Downloader (`06-download-hunyuan3d-models.sh`), MCP (`/3d`) & 3D-Viewer (`:3005`) eingerichtet *(einmalig Downloader für Checkpoint starten)*
- [ ] **TRELLIS / TRELLIS.2 (`ComfyUI-Trellis2-AMD`)** — Optionales Zweitmodell neben Hunyuan3D 2.1
- [x] **OpenSCAD + Qwen4/Flash-Next** — `3D- & CAD-Hub (:3005)` mit Three.js `.stl`/`.glb`-Viewer, KI-CAD-Generator & MCP (`/cad` + `:9000/openscad/docs`) live
- [x] **Blender + BlenderMCP** — `blender_mcp_addon.py` (`:9876`), On-Demand `blender-studio (:3006)` in Dockge, Native-Setup & MCP (`/blender` + `:9000/blender/docs`) eingerichtet

## 💻 Coding, Agenten & Automation
- [ ] **ComfyUI-MCP-Server (`mcpo`)** — Bilder und 3D-Meshes direkt aus OpenWebUI oder OpenCode heraus über ComfyUI generieren lassen
- [ ] **GitHub / Git-PR-Reviewer-Agent** — Lokaler Pre-Commit/PR-Review mit `strata/qwen3.8-flash-next` oder `strata/qwen4-35b-a3b` vor jedem Push
- [ ] **Playwright / Browser-MCP** — Lokale Web-Apps automatisch im Browser klicken, testen und UI-Fehler per Screenshot prüfen
- [x] **Jupyter / Python-Code-Sandbox-MCP** — Sichere Ad-hoc-Datenanalyse, CSV/Excel-Auswertung und Diagramm-Erstellung im Chat (`python-sandbox` Zero-Internet + `mcpo :9000/python-sandbox/docs` + `/sandbox`)
- [ ] **Unzensiertes Security- & Pentest-Audit** — Codebase-Schwachstellenanalyse lokal über `llama3.3-70b-abliterated-speculative` (Port 5002)

## 📚 RAG, Wissen & Dokumente
- [ ] **Obsidian / Notizen-RAG mit `bge-m3`** — Lokale Wissensdatenbank in OpenWebUI oder Digital-Twin-Memory semantisch durchsuchbar machen
- [x] **Lokaler PDF-/Vertrags- & Rechnungs-Scanner (`qwen2.5vl:7b`)** — Drag-&-Drop Upload + `PyMuPDF4LLM` (0 MB VRAM) + automatischer `qwen2.5vl:7b` Vision-OCR-Fallback direkt im `Memory-Studio (:3004/?tab=ingest)` eingebaut
- [ ] **Meeting- & Vorlesungs-Protokollierer** — Audio aufnehmen, per lokalem Whisper transkribieren und mit `strata/qwen4-35b-a3b` in To-dos & Zusammenfassungen verwandeln

## 🎙️ Vision, Audio & Alltag
- [x] **Vollständiger lokaler Sprach-Assistent** — `speaches (:8000)` (`HF_HOME`-Fix + `Whisper-v3-Turbo` STT + `Kokoro-82M-v1.0-ONNX` & `piper-de_DE-thorsten-high` OpenAI-TTS `/v1/audio/speech` + `speak.sh` + Open WebUI Voice-Integration, `0 MB VRAM`)
- [ ] **Optional (Tool 9B): `ACE-Step` lokale Musik- & Song-Generierung** — Native ComfyUI 0.38 Core-Workflows für Text/Lyrics-zu-Musik bei Bedarf aktivieren
- [ ] **Optional (Tool 10B): `UI-TARS Desktop` (`bytedance/UI-TARS-desktop`)** — Visueller „Computer-Use“-Desktop-Agent für Nicht-Browser-Programme unter Linux/Wayland (für Web-Apps bevorzugt `Playwright MCP` nutzen)
- [ ] **UI- & Screenshot-Debugger** — Fehlermeldungen oder App-Screenshots in OpenWebUI/OpenCode direkt von `strata/qwen4-35b-a3b` (multimodal) oder `ollama/qwen2.5vl:7b` analysieren lassen
- [ ] **Video- & Bild-Batch-Tagging** — Lokale Foto-/Asset-Ordner automatisch verschlagworten und durchsuchbar machen
- [ ] **E-Mail- & Text-Entwurfs-Assistent mit Thinking-Toggle** — Schnelle Antworten mit `--think=false` / `low` und komplexe Schreiben mit `high`

## 🧬 Modell-Erweiterung, Fine-Tuning & Merging (Tool 7 · On-Demand auf ROCm 48 GB)
- [ ] **LLaMA-Factory (`hiyouga/LLaMA-Factory` + `LlamaBoard` Web-UI)** — Eigene LoRA-/QLoRA-/DPO-Adapter für LLMs & Vision-Modelle im Browser auf der W7800 trainieren und als GGUF exportieren (On-Demand, 0 MB Idle-VRAM)
- [ ] **MergeKit (`arcee-ai/mergekit`)** — Stärken mehrerer lokaler Modelle (z. B. Coding + Deutsch/Stil via SLERP / DARE-TIES) ohne GPU-Training per YAML-Rezept verschmelzen
- [ ] **AI-Toolkit (`ostris/ai-toolkit`) / OneTrainer** — Eigene Bild- und Video-LoRAs (Flux, SDXL, Wan 2.2) lokal auf 48 GB VRAM trainieren
- [x] **Im KI-Cockpit (`:3001`):** Interaktives `Gedächtnis- & Vault-Studio (:3004)` als Cockpit-Tab `🧠 Gedächtnis & Vault` zum direkten Durchsuchen, Bearbeiten & Befördern von `agent_memory.db` (`MEMORY.md`) und dem 3-Ebenen-Obsidian-Vault im Browser
- [ ] **Schritt 11 · Selbstlernendes Gedächtnis & Skill-Evolution (`NousResearch/hermes-agent`-Prinzip vs. nativer `n8n` + `Memory-Studio` Lern-Loop)** — Automatische Extraktion gelöster Bugs/Entscheidungen, prozedurale `SKILL.md`-Destillation & nächtliche Vault-Konsolidierung mit Quarantäne-Freigabe (`Ebene 1/2 -> 1-Klick-Freigabe nach Ebene 3`) gegen Halluzinations-Drift
- [ ] **Schritt 12 · Interaktiver Modell-Entscheidungsfinder, VRAM-Kalkulator & Downloader im Cockpit** — Modernisiert das verwaiste `model-entscheidungsfinder.py` als Web-Studio im `KI-Cockpit (:3001)` (Aufgabe + freies VRAM-Budget wählen -> beste lokale Empfehlung + HuggingFace/Ollama `41-GiB`-Fit-Rechner & 1-Klick-Modell-Download)
- [ ] **Schritt 13 · Anti-Loop Code-Validation & App-Debug-Architektur** — `llama3.3-70b-abliterated` nur noch für `@security`/Pentest nutzen; `@reviewer` & Validator auf Cross-Family-Prüfung (`Inkling-2-Mini` / `Flash-Next 125B` + optional `Gemma 4 31B` / `Devstral`) mit echter `python-sandbox`-/Playwright-Testausführung und hartem 3-Strike-Loop-Breaker umstellen
- [ ] **Schritt 14 · System-Inventur & Sicheres Aufräumen (SSD aktuell 82 % / 656 GB belegt)** — Vollständiger Audit & sichere Bereinigung (mit Freigabe-Checkliste) von ungenutzten/doppelten Modellen (Ollama, `/home/models`, `Strata-data`, `ComfyUI`), verwaisten Docker-Images/-Volumes, Alt-Skripten und Caches
- [ ] **Schritt 15 · Gesamt-Check offener TODOs aus allen Chats + Git Commit & Push aller lokalen Projekte** — Vorab-Scan über alle bisherigen Chat-Verläufe/Transkripte und Unterprojekte auf noch offene Aufgaben, danach Prüfung aller Git-Repos (inkl. neuer Ordner wie `ki-cockpit`, `n8n-automation`, `3d-cad-studio`), Conventional-Commits & Push auf die konfigurierten Remotes
- [ ] **Schritt 16 · End-to-End Funktions-Prüfung & Interaktive Führung durch alle (neuen) Werkzeuge** — Live-Systemtest aller Ports/Container/APIs und geführte Schritt-für-Schritt-Tour durch die Bedienung (Gedächtnis & Vault steuern, VRAM-Arbiter anpassen, 3D/CAD, Sprache, Sandbox, n8n, Entscheidungsfinder)
