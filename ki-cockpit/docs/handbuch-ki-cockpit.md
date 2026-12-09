# 📘 Handbuch: Zentrales KI-Cockpit (`Homepage`)

## 1. Warum dieses Setup?
Mit wachsender Zahl lokaler KI-Werkzeuge (LLMs, Speculative Decoding, Bild/Video, STT/TTS, MCP-Server, Sidecars und später 3D/Fine-Tuning) verliert man schnell den Überblick über Ports, aktive Container und vor allem über die **41-GiB-VRAM-Stabilitätsgrenze** der AMD Radeon PRO W7800.

Das `ki-cockpit` bündelt alles an **einer einzigen Adresse (`http://127.0.0.1:3001`)** bei **0 MB GPU-VRAM-Verbrauch**:
1. **W7800 Echtzeit-Wächter (`w7800-telemetry`):** Liest alle 5 Sekunden direkt aus `/sys/class/drm` (ohne ROCm-Kontext!) den exakten VRAM-Verbrauch, die verbleibende Reserve bis zum 41-GiB-Limit, Hotspot-/VRAM-Temperatur, Lüfterdrehzahl, Watt-Profil (`200W` vs. `230W`) sowie über `/api/ps` die aktuell geladenen Ollama-/Strata-Modelle.
2. **Zero-Trust Docker-Überwachung (`cockpit-docker-proxy`):** Statt `/var/run/docker.sock` direkt in das Web-Dashboard zu hängen, schaltet ein `docker-socket-proxy` auf dem internen Netz `cockpit-internal` (`internal: true`) sämtliche Schreiboperationen hart ab (`POST=0`). Homepage darf Container-Zustände nur lesen, niemals Container manipulieren.
3. **Automatische Live-Updates über YAML:** Alle Karten liegen klarschriftlich in `configs/homepage/services.yaml`. Sobald du die Datei speicherst, aktualisiert Homepage die Ansicht automatisch ohne Container-Neustart.

---

## 2. Neues Tool im Cockpit ergänzen (in 15 Sekunden)
Jedes weitere Tool, das wir implementieren, fügst du einfach als neuen Block in `configs/homepage/services.yaml` hinzu:

```yaml
    - Mein Neues KI-Tool (:8123):
        icon: mdi-cube-scan
        href: http://127.0.0.1:8123
        server: ai-docker          # Optional: zeigt Live-Container-Status (Grün/Rot + CPU/RAM)
        container: mein-container
        siteMonitor: http://mein-container:8123/health  # Optional: HTTP-Latenz-Check
        description: "Kurzbeschreibung & wichtigste Start-/VRAM-Optionen"
```

Alternativ erkennt Homepage auch **Docker-Labels** direkt in fremden `docker-compose.yml`-Dateien (`homepage.group`, `homepage.name`, `homepage.href`, `homepage.description`), sodass sich neue Stacks komplett von selbst ins Cockpit eintragen können!
