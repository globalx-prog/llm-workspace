# Projektideen (50 lokale KI-, Software- & Hardware-Projekte)

## 1. Coding, DevTools & KI-Agenten (8)
- [ ] **Lokaler PR- & Code-Review-Bot** — Prüft Git-Diffs automatisch auf Bugs, Performance und Stil vor jedem Commit
- [ ] **Multi-Agent-Bugfix-Pipeline** — Ein Plan-Agent analysiert Fehler-Logs, ein Build-Agent schreibt den Fix und führt Tests aus
- [ ] **Automatischer Unit-Test-Generator** — Erzeugt fehlende Pytest-/Jest-Tests für bestehende Repositories mit Coverage-Check
- [ ] **Legacy-Code-Erklärer & Refactoring-Assistent** — Dokumentiert unkommentierte Alt-Projekte und zerlegt Monolithen in saubere Module
- [ ] **Eigenes Terminal-CLI mit Natural-Language-Modus** — Übersetzt deutsche Beschreibungen sicher (mit Vorschau) in `bash`/`git`/`docker`-Befehle
- [ ] **Log- & Crash-Analyzer-Daemon** — Überwacht System-/Docker-Logs live und schlägt bei Fehlern direkt Ursachen + Fixes vor
- [ ] **API-Mock- & Schema-Generator** — Baut aus einer OpenAPI-/JSON-Beschreibung sofort laufende FastAPI-Backends inkl. Testdaten
- [ ] **Lokaler Prompt- & Benchmark-Tracker** — Testet neue Modelle automatisch gegen eigene Standard-Prompts und loggt Tempo/Qualität

## 2. 3D, CAD, Grafik & Medien (7)
- [ ] **Text-zu-3D-Druck-Generator (OpenSCAD + LLM)** — Erstellt parametrische Gehäuse, Halterungen und Adapter als `.stl` per Maßangabe
- [ ] **Image-to-3D-Asset-Pipeline (ComfyUI + Hunyuan3D/TRELLIS)** — Wandelt Produktfotos oder Konzepte in texturierte `.glb`-Modelle um
- [ ] **Blender-Szenen-Regisseur via MCP** — Baut 3D-Räume, Licht-Setups und Kamerafahrten direkt über Chat-Kommandos in Blender
- [ ] **Lokaler Sprite- & Game-Asset-Creator** — Generiert konsistente 2D-Tilesets, Icons und Normal-Maps über ComfyUI-Workflows
- [ ] **Automatisches Foto- & Asset-Archiv-Tagging** — Analysiert lokale Bilder per Vision-LLM und schreibt durchsuchbare IPTC/XMP-Tags
- [ ] **Thumbnail- & Social-Media-Baukasten** — Kombiniert ComfyUI-Hintergründe, Freisteller und Typografie vollautomatisch per Vorlage
- [ ] **Video-Zusammenfasser & Kapitel-Generator** — Extrahiert Keyframes + Transkript aus Videos und erstellt strukturierte Timestamps

## 3. Wissen, RAG & Produktivität (7)
- [ ] **Privates Obsidian-/Markdown-Second-Brain (`bge-m3`)** — Semantische Suche und Chat über alle eigenen Notizen mit Quellenangabe
- [ ] **Beleg-, Rechnungs- & Vertrags-Scanner (`qwen2.5vl`)** — Liest PDFs/Fotos aus, benennt Dateien automatisch um und exportiert Buchhaltungs-CSV
- [ ] **Wissenschaftlicher Paper-Synthesizer** — Zerlegt Fach-PDFs in Kernaussagen, Methodik, offene Fragen und BibTeX-Einträge
- [ ] **Lokaler E-Mail-Triage- & Entwurfs-Assistent** — Sortiert Posteingänge nach Priorität und formuliert passende Antwort-Entwürfe
- [ ] **Meeting- & Vorlesungs-Protokollant** — Transkribiert Aufnahmen lokal per Whisper und extrahiert Entscheidungen sowie To-dos
- [ ] **Persönlicher Lern- & Karteikarten-Coach** — Erzeugt aus Skripten/Büchern automatisch Anki-Decks mit Verständnisfragen
- [ ] **Offline-Reise- & Routenplaner** — Plant Tagesabläufe, Packlisten und ÖPNV-/Budget-Übersichten aus lokalen Dokumenten

## 4. Sprache, Audio & Desktop-Assistent (7)
- [ ] **Voll-lokaler Push-to-Talk-Sprachassistent** — Whisper STT + `strata/qwen4-35b-a3b` + lokales TTS (Kokoro/Piper) ohne Cloud-Anbindung
- [ ] **Live-Diktat mit Formatierung für Code & Mails** — Wandelt gesprochene Sprache direkt in sauber formatierten Text oder Code-Kommentare um
- [ ] **Desktop-Screenshot-Helfer auf Knopfdruck** — Nimmt den aktiven Bildschirmbereich auf und erklärt Fehlermeldungen oder UI-Elemente
- [ ] **Podcast- & Hörbuch-Kapitel-Splitter** — Schneidet lange Audiodateien anhand von Sprecherwechseln und Themen automatisch zu
- [ ] **Echtzeit-Übersetzungs-Overlay** — Übersetzt fremdsprachige Meetings, Streams oder PDFs lokal in Echtzeit
- [ ] **Sprachgesteuerte Smart-Home-/PC-Steuerung** — Führt definierte Skripte (Licht, Audio, Lüfterprofil, GPU-Modus) per Sprachbefehl aus
- [ ] **Stimmen- & Soundeffekt-Bibliothek für eigene Projekte** — Generiert lizenzfreie Jingles, UI-Sounds und Sprecher-Takes lokal

## 5. Web-Apps, Daten & Visualisierung (7)
- [ ] **Interaktives Finanz- & Ausgaben-Dashboard** — Importiert Konto-CSVs, kategorisiert Buchungen lokal und visualisiert Cashflows
- [ ] **Lokaler SQL- & CSV-Datenanalyst** — Wandelt deutsche Fragen in DuckDB/SQLite-Abfragen um und rendert passende Charts
- [ ] **Eigenes Bookmark- & Read-it-Later-Archiv** — Speichert Webseiten lokal als Markdown, fasst sie zusammen und verknüpft Themen
- [ ] **Hardware- & GPU-Telemetrie-Web-UI** — Zeigt VRAM, Temperaturen, Lüfterkurven und aktive LLM-Engines in Echtzeit im Browser
- [ ] **Lokaler Formular- & Bewerbungs-Generator** — Passt Lebenslauf/Anschreiben lokal an Stellenanzeigen an und exportiert sauberes PDF
- [ ] **Rezept- & Wochenplan-App aus Vorratsliste** — Schlägt Gerichte anhand vorhandener Zutaten vor und erstellt eine Einkaufsliste
- [ ] **Wohnungs- & Preisvergleichs-Tracker** — Überwacht lokale Merklisten/Exposés, extrahiert Eckdaten und warnt bei Ausreißern

## 6. Security, Netzwerk & Homelab (7)
- [ ] **Unzensierter Code- & Config-Security-Auditor** — Prüft Dockerfiles, Nginx-Configs und Skripte auf Fehlkonfigurationen (Port 5002)
- [ ] **Lokaler Phishing- & E-Mail-Header-Prüfer** — Analysiert verdächtige Mails, Links und SPF/DKIM-Header komplett offline
- [ ] **Firewall- & Fail2Ban-Log-Wächter** — Fasst tägliche Zugriffs-Anomalien verständlich zusammen und schlägt Block-Regeln vor
- [ ] **Automatisierter Backup- & Snapshot-Prüfer** — Verifiziert Backups regelmäßig durch Test-Restores und meldet Abweichungen
- [ ] **Home-Lab-Runbook-Generator** — Dokumentiert laufende Docker-Stacks, Ports und Systemd-Services automatisch als Wiki
- [ ] **DNS-/AdGuard-Traffic-Erklärer** — Erkennt ungewöhnliche ausgehende Domains im Heimnetz und ordnet sie Geräten zu
- [ ] **Lokaler Passwort- & Secret-Scanner für Repos** — Durchsucht Projektordner vor dem Teilen nach versehentlich gespeicherten API-Keys

## 7. Experimente, Games & Kreatives (7)
- [ ] **Dynamischer Pen-&-Paper- / RPG-Spielleiter** — Verwaltet Weltzustand, Inventar und NSCs über JSON-State plus ComfyUI-Szenenbilder
- [ ] **Interaktives Text-Adventure mit 3D-Vorschau** — Erzeugt zu jedem neu betretenen Raum passende Bilder oder Mini-3D-Objekte
- [ ] **Debatten- & Devil’s-Advocate-Sparring** — Zwei lokale Modelle diskutieren eine Idee aus gegensätzlichen Perspektiven bis zum Fazit
- [ ] **Musik- & Lyrics-Ideen-Studio** — Kombiniert Strophen-/Reim-Assistent mit lokaler MIDI-/Audio-Skizzen-Erzeugung
- [ ] **Persönlicher Schreib- & Weltbau-Kanon-Wächter** — Prüft Roman- oder Lore-Kapitel auf Logikfehler und Widersprüche zur Wiki-Basis
- [ ] **Schach-/Rätsel-Erklärbot mit Schritt-Analyse** — Zerlegt knifflige Logik-, Mathe- oder Spielzüge verständlich Schritt für Schritt
- [ ] **Retro-Terminal-Dashboard im CRT-Look** — Vereint Systemstatus, News-Feed, Wetter und Quick-Chat in einer schlanken TUI
