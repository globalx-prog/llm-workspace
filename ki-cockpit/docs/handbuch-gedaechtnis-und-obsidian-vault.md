# 📘 Praxis-Anleitung: Lokales Gedächtnis & 3-Ebenen Obsidian-Vault optimal nutzen

> **Schnelleinstieg im Browser:**  
> * **Cockpit-Übersicht:** `http://127.0.0.1:3001` ➔ Tab **`🧠 Gedächtnis & Vault`**  
> * **Memory- & Vault-Studio:** `http://127.0.0.1:3004` *(4 Ansichten: Fakten · 3-Ebenen-Vault · Wissens-Graph · Dokument-/OCR-Scanner)*  
> * **Physischer Vault-Ordner (für Obsidian Desktop):** `/home/clemi/Projekte/LLM/digital-twin-memory/vault`

---

## 1. Wann nutze ich welche der beiden Gedächtnis-Schichten?

```mermaid
flowchart LR
    A["Kurze Systemregel / Port / Vorliebe<br/>(1–3 Sätze, soll IMMER gelten)"] --> B["📌 Fakten-Gedächtnis<br/>(agent_memory.db + MEMORY.md)"]
    C["Dokument / PDF / Rechnung / Notiz / Konzept<br/>(Ausführliches Wissen & Projekte)"] --> D["📚 3-Ebenen Obsidian-Vault<br/>(vault/01..03 + FTS5-Index)"]
```

| Eigenschaft | **📌 Fakten-Gedächtnis (`?tab=facts`)** | **📚 3-Ebenen Obsidian-Vault (`?tab=vault`)** |
| :--- | :--- | :--- |
| **Zweck** | Deine „Goldenen Regeln“ (Ports, Hardware-Grenzen, Coding-Stil, aktuelle Modell-Rollen) | Dein **Zweites Gehirn** für Dokumente, Recherchen, Rechnungen, Studium/Beruf & Projekt-Dokus |
| **Umfang** | Kompakt (15–40 Einträge, wird bei OpenCode komplett in den Startkontext geladen!) | Unbegrenzt (hunderte PDFs & Markdown-Notizen, wird gezielt per FTS5-Suche durchsucht) |
| **Bedienung** | Browser `:3004/?tab=facts` · Chat `/merke` & `/erinnere` · Terminal `./scripts/memory.sh` | Browser `:3004/?tab=vault` · Obsidian App · Chat `/gehirn` · Terminal `./digital-twin-memory/scripts/brain_cli.sh` |

---

## 2. Wie wird der Obsidian-Vault grafisch dargestellt? (2 Wege)

### Weg A: Direkt im Browser über den neuen `🕸️ Wissens-Graph` (`http://127.0.0.1:3004/?tab=graph`)
* Zeigt **alle Notizen aller 3 Ebenen** als farbcodiertes Kraftfeld-Netzwerk:
  * **🟣 Violett (groß) = Ebene 3 (`Permanent Brain · 3.5x`)** – dein verifiziertes Kernwissen im Zentrum.
  * **🟠 Gold (mittel) = Ebene 2 (`Literature Notes · 2.0x`)** – Zusammenfassungen & Exzerpte.
  * **⚪ Silber (klein) = Ebene 1 (`Fleeting Notes · 1.0x`)** – frisch importierte Rohdokumente & Notizen.
* **Bedienung:** Mausrad = Zoomen, Ziehen = Verschieben, Suchfeld oben = Knoten hervorheben, **Klick auf einen Knoten = öffnet die Notiz sofort im Markdown-Editor**!

### Weg B: Nativ in der kostenlosen **Obsidian Desktop-App** (für Power-User)
Da dein Vault aus 100 % reinem lokalem Markdown mit Standard-YAML-Frontmatter und `[[WikiLinks]]` besteht, kannst du parallel jederzeit die offizielle Obsidian-Desktop-App nutzen:
1. In Obsidian auf **„Open folder as vault“ (Ordner als Vault öffnen)** klicken.
2. Diesen Pfad auswählen: `/home/clemi/Projekte/LLM/digital-twin-memory/vault`
3. Jede Änderung in Obsidian und jede Änderung im Browser (`:3004`), in `Open WebUI`, `OpenCode` oder `n8n` arbeitet auf **exakt denselben Dateien** (ein Klick auf `🔄 FTS5-Index Sync` in `:3004` aktualisiert sofort den KI-Suchindex).

---

## 3. Wie nutze ich das 3-Ebenen-System im Alltag am sinnvollsten? (Der goldene Workflow)

Das Geheimnis, warum deine lokalen KI-Modelle im Vault **nicht in veralteten Notizen ertrinken**, ist die **3-stufige Gewichtung (`1.0x` → `2.0x` → `3.5x`)**:

1. **Stufe 1 – Reinwerfen ohne Nachdenken (`📥 Dokument- & OCR-Scanner`, Ebene 1 · `1.0x`):**
   * Öffne `http://127.0.0.1:3004/?tab=ingest` und ziehe ein **PDF, Word/LibreOffice-Dokument, CSV oder ein Foto/Scan einer Rechnung** in die Dropzone.
   * Normale Dokumente werden mit **`0 MB VRAM`** (`PyMuPDF4LLM`) konvertiert; bei Bildern oder Scan-PDFs liest dein lokales **`qwen2.5vl:7b`** Text & Tabellen automatisch per Vision-OCR aus.
   * Alles landet sauber verschlagwortet in `01_fleeting_notes/` (niedrigste Priorität `1.0x`, müllt dein Kernwissen also nicht zu!).
2. **Stufe 2 – Verdichten (`⬆️ Nach Ebene 2`, `2.0x`):**
   * Ist ein Dokument wichtig, öffnest du es in `:3004/?tab=vault` und klickst auf **`⬆️ Nach Ebene 2`**.
   * Dort kürzt du es auf die wichtigsten Fakten/Zitate zusammen (das Studio setzt automatisch den Rückverweis `[[01_fleeting_notes/...]]` für den Wissens-Graphen!).
3. **Stufe 3 – Adeln zum Kernwissen (`🟣 Nach Ebene 3`, `3.5x`):**
   * Eigene Entscheidungen, feste Architektur-Konzepte und bewährte Lösungen speicherst oder beförderst du nach **Ebene 3 (`03_permanent_brain`)**.
   * Wenn du später in `OpenCode` (`/gehirn <Thema>`), `Open WebUI` oder `n8n` fragst, gewinnt Ebene 3 durch den **3,5-fachen Relevanz-Boost** immer gegen rohes Hintergrundrauschen!
