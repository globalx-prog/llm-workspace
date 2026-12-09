# 📚 Zentrale Dokumentationsübersicht (`docs/`)

> **Architektur-Standard:** Variante A – Thematische Gliederung mit zweistelligem Nummern- und Buchstaben-Präfix (`00a-z` bis `05a-z`).  
> **Prinzip:** Alle Dokumente in diesem Verzeichnis sind symbolische Verknüpfungen (Symlinks) auf die modularen Quell-Dokumentationen der jeweiligen Fachbereiche. Änderungen an den Quelldateien spiegeln sich hier unmittelbar wider.

---

## 🧭 Thematischer Index & Schnellzugriff

```text
docs/
├── 00_...  🗺️  System-Architektur, Einstieg & Landkarten
├── 01_...  ⚡  Hardware, VRAM, Kühlung & System-Tuning (AMD W7800)
├── 02_...  🧠  LLM-Modelle, Benchmarks, Tuning & Vergleiche
├── 03_...  🤖  Agenten-CLI, Coding-Assistenten, Gedächtnis & Automation
├── 04_...  🎨  Bild- & Video-KI (ComfyUI / Wan 2.2 / MiniMax / FLUX)
└── 05_...  🌐  Netzwerk, Web-Stack, Container & Spracheingabe
```

---

### 🗺️ 00 – System-Architektur, Einstieg & Landkarten

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [00a_Ordner-STRUKTUR.md](00a_Ordner-STRUKTUR.md) | Ausführliche Verzeichnis- und Architekturreferenz des gesamten Workspaces. |
| [00b_SYSTEM_LANDKARTE_UND_TOOL_MATRIX.md](00b_SYSTEM_LANDKARTE_UND_TOOL_MATRIX.md) | Grafische Gesamt-Landkarte aller umgesetzten & möglichen Agenten-Tools und CLI-Workflows. |
| [00c_GESAMTDOKU_SETUP_VON_SCRATCH.md](00c_GESAMTDOKU_SETUP_VON_SCRATCH.md) | Vollständige Schritt-für-Schritt Gesamtdoku für den Neuaufbau des Systems von Grund auf (Phase 0–7). |

---

### ⚡ 01 – Hardware, VRAM, Kühlung & System-Tuning (AMD W7800)

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [01a_vram-und-modell-leitfaden.md](01a_vram-und-modell-leitfaden.md) | Leitfaden für VRAM-Sicherheit, Allokationsgrenzen und Schutz vor Kernel-Freezes. |
| [01b_SPEICHERBEDARF_UND_HARDWARE_ALLOKATION.md](01b_SPEICHERBEDARF_UND_HARDWARE_ALLOKATION.md) | Detaillierte VRAM- und RAM-Bedarfsanalysen für parallelen Desktop- und Modellbetrieb. |
| [01c_SYSTEM_TUNING_SWAP_UND_STABILITAET.md](01c_SYSTEM_TUNING_SWAP_UND_STABILITAET.md) | NVMe-Swap-Management, swappiness-Konfiguration und ROCm-Stabilitätsschutz. |
| [01d_LUEFTERSTEUERUNG_LACT_UND_HARDWARE_KOEXISTENZ.md](01d_LUEFTERSTEUERUNG_LACT_UND_HARDWARE_KOEXISTENZ.md) | Lüfterkurven-Tuning mit LACT, Geräuschpegel-Optimierung und Sensor-Monitoring. |
| [01e_LEISTUNG_LUEFTER_SCHALTUNG_UND_PERFORMANCE_GEWINN.md](01e_LEISTUNG_LUEFTER_SCHALTUNG_UND_PERFORMANCE_GEWINN.md) | Analyse von Taktraten, Thermal Throttling und Performance-Gewinn unter Dauerlast. |
| [01f_FESTPLATTEN_OPTIMIERUNG_UND_MODELL_PUFFER_ANALYSE.md](01f_FESTPLATTEN_OPTIMIERUNG_UND_MODELL_PUFFER_ANALYSE.md) | NVMe-Cache, Lese-/Schreibgeschwindigkeiten beim Laden von Modellen und Pufferanalysen. |
| [01g_SICHERHEIT_KONTEXT_UND_TOP3_OPTIMIERUNG.md](01g_SICHERHEIT_KONTEXT_UND_TOP3_OPTIMIERUNG.md) | Absicherung gegen OOM-Crashes bei sehr großen Kontextfenstern (32k+). |

---

### 🧠 02 – LLM-Modelle, Benchmarks, Tuning & Vergleiche

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [02a_MODELL_UEBERSICHT_UND_BEWERTUNG.md](02a_MODELL_UEBERSICHT_UND_BEWERTUNG.md) | Master-Benchmark und Qualitätsbewertung aller lokalen LLMs, Bild- und Video-Modelle. |
| [02b_LOKALE_TOP5_VS_CLOUD_FLAGGSCHIFFE.md](02b_LOKALE_TOP5_VS_CLOUD_FLAGGSCHIFFE.md) | Direkter Vergleich: Lokale Top-5 Modelle vs. GPT-4o, Claude 3.5 Sonnet & Gemini Pro. |
| [02c_GROSSE_MODELLE_HYBRID_VERGLEICH.md](02c_GROSSE_MODELLE_HYBRID_VERGLEICH.md) | Hybrides Offloading großer Modelle (70B+) über GPU-VRAM und DDR5-System-RAM. |
| [02d_Geladene_MODELLE_VERGLEICH_UND_KONTEXT.md](02d_Geladene_MODELLE_VERGLEICH_UND_KONTEXT.md) | Inferenzgeschwindigkeiten, KV-Cache-Auslastung und Token-Durchsatz geladener Modelle. |
| [02e_MODELL_GESCHWINDIGKEITEN_STELLSCHRAUBEN_KONTEXTMATRIX.md](02e_MODELL_GESCHWINDIGKEITEN_STELLSCHRAUBEN_KONTEXTMATRIX.md) | Matrix aller Optimierungs-Stellschrauben für maximale Token/s unter ROCm. |
| [02f_BENCHMARK_RESULTS.md](02f_BENCHMARK_RESULTS.md) | Automatisiert erfasste Benchmark-Messergebnisse und Auswertungen. |
| [02g_benchmark_guide.md](02g_benchmark_guide.md) | Leitfaden zur Durchführung reproduzierbarer llama.cpp- und Ollama-Benchmarks. |
| [02h_LLM_SPEEDUP_UND_SPECULATIVE_DECODING.md](02h_LLM_SPEEDUP_UND_SPECULATIVE_DECODING.md) | Spekulatives Decodieren mit Draft-Modellen für verdoppelte Ausgabegeschwindigkeiten. |
| [02i_empfohlene_modelle.odt](02i_empfohlene_modelle.odt) | Ausführliche Modell-Empfehlungen als formatiertes Dokument. |
| [02j_vergleichsmatrix_alle_modelle.csv](02j_vergleichsmatrix_alle_modelle.csv) | Rohdaten-Vergleichstabelle aller getesteten Modelle. |
| [02k_vergleichsmatrix_lokal_vs_cloud.ods](02k_vergleichsmatrix_lokal_vs_cloud.ods) | Tabellenkalkulation zum detaillierten Leistungs- und Kostenvergleich Lokal vs. Cloud. |
| [02l_vergleichsmatrix_qwen_coder.csv](02l_vergleichsmatrix_qwen_coder.csv) | Spezifische Benchmark-Tabelle für die Qwen-Coder-Modellfamilie. |

---

### 🤖 03 – Agenten-CLI, Coding-Assistenten, Gedächtnis & Automation

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [03a_AGENT_CLI_KOMPLETTHANDBUCH.md](03a_AGENT_CLI_KOMPLETTHANDBUCH.md) | Umfassendes Handbuch zu OpenCode, Goose CLI, Subagenten und MCP-Tools. |
| [03b_TAEGLICHER_PRAXIS_GUIDE.md](03b_TAEGLICHER_PRAXIS_GUIDE.md) | Täglicher Leitfaden: Best Practices für Prompts, Sitzungen, Terminal-Tools & Hotkeys. |
| [03c_LOKALES_GEDAECHTNIS_UND_DEFAULT_CONFIG.md](03c_LOKALES_GEDAECHTNIS_UND_DEFAULT_CONFIG.md) | Das lokale Dual-Gedächtnis (Dateibasiert + SQLite) und Standard-Profile. |
| [03d_MCPO_GATEWAY_UND_OPENAPI_TOOLS.md](03d_MCPO_GATEWAY_UND_OPENAPI_TOOLS.md) | MCPO-Proxy-Gateway: Lokale MCP-Tools standardisiert für Agenten bereitstellen. |
| [03e_PRAXIS_LEITFADEN_GROSSE_PROJEKTE.md](03e_PRAXIS_LEITFADEN_GROSSE_PROJEKTE.md) | Multi-Agenten-Workflow, Task-Zerlegung und Git-Worktree-Isolierung für Großprojekte. |
| [03f_N8N_MULTIMODAL_WORKFLOW_STUDIO.md](03f_N8N_MULTIMODAL_WORKFLOW_STUDIO.md) | Lokale n8n-Automatisierung (:5678): Visuelle Pipelines für LLM, Whisper, ComfyUI & Obsidian. |
| [03g_GEDAECHTNIS_UND_OBSIDIAN_VAULT_PRAXISGUIDE.md](03g_GEDAECHTNIS_UND_OBSIDIAN_VAULT_PRAXISGUIDE.md) | Praxis-Handbuch für Memory- & Vault-Studio (:3004), 3-Ebenen-Obsidian-Vault, Wissens-Graph & PDF/OCR-Ingest. |

---

### 🎨 04 – Bild- & Video-KI (ComfyUI / Wan 2.2 / MiniMax / FLUX)

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [04a_BILD_UND_VIDEO_KI_VERGLEICH_UND_TOP_PLAYER.md](04a_BILD_UND_VIDEO_KI_VERGLEICH_UND_TOP_PLAYER.md) | Feature-Vergleich aktueller Bild- und Videomodelle (FLUX.2, Wan 2.2, MiniMax H3). |
| [04b_HANDBUCH_BILD_UND_VIDEO_KI.md](04b_HANDBUCH_BILD_UND_VIDEO_KI.md) | Das vollständige ComfyUI-Handbuch mit Workflows, VRAM-Management & ROCm-Tuning. |
| [04c_SICHERHEITSGUIDE_OLLAMA_COMFYUI.md](04c_SICHERHEITSGUIDE_OLLAMA_COMFYUI.md) | Kollisionsschutz & Watchdog-Regeln beim Mischbetrieb von Ollama und ComfyUI. |
| [04d_SPEICHER_UND_WORKFLOW_GUIDE.md](04d_SPEICHER_UND_WORKFLOW_GUIDE.md) | Workflow-Optimierung, Auflösungsskalierung und NVMe-Swap-Schutz bei Videogenerierung. |
| [04e_FILM_PRODUKTIONS_LEITFADEN_SETTINGS.md](04e_FILM_PRODUKTIONS_LEITFADEN_SETTINGS.md) | Regie- und Kameraführung, Storyboarding und ideale Videoeinstellungen in ComfyUI. |
| [04f_3D_UND_CAD_STUDIO.md](04f_3D_UND_CAD_STUDIO.md) | 3D- & CAD-Studio: OpenSCAD (:3005), BlenderMCP (:3006/:9876) & ComfyUI Hunyuan3D 2.1 (.stl/.glb). |

---

### 🌐 05 – Netzwerk, Web-Stack, Container & Spracheingabe

| Präfix & Datei | Beschreibung & Ziel |
| :--- | :--- |
| [05a_DOCKER_NATIV_OHNE_DESKTOP_LEITFADEN.md](05a_DOCKER_NATIV_OHNE_DESKTOP_LEITFADEN.md) | Schlanker Docker Engine Betrieb unter Ubuntu ohne GUI-Overhead. |
| [05b_OPEN_WEBUI_BILDGENERIERUNG_UND_MODELL_KOMBINATIONEN.md](05b_OPEN_WEBUI_BILDGENERIERUNG_UND_MODELL_KOMBINATIONEN.md) | Integration von ComfyUI-Bildgenerierung direkt in Open WebUI Chats. |
| [05c_CLOUDFLARE_TUNNEL_UND_SICHERHEIT.md](05c_CLOUDFLARE_TUNNEL_UND_SICHERHEIT.md) | Cloudflare Zero Trust Tunnel: Sichere Verschlüsselung, Port-Freigaben und Rollback. |
| [05d_wo_liegen_docker.odt](05d_wo_liegen_docker.odt) | Dokumentation zur Speicherort-Verwaltung und Migration von Docker-Containern. |
| [05e_SPRACHEINGABE_ANLEITUNG.md](05e_SPRACHEINGABE_ANLEITUNG.md) | Systemweites Wayland Push-to-Talk Diktat (`Super + V`) via lokales Whisper & Kokoro/Piper TTS. |
| [05f_KI_COCKPIT_HOMEPAGE_HANDBUCH.md](05f_KI_COCKPIT_HOMEPAGE_HANDBUCH.md) | KI-Cockpit (:3001), Doku-Reader (:3002), Auto-VRAM-Arbiter (:3003) & Dockge Stack-Manager (:5001). |
