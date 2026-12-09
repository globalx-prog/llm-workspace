#!/usr/bin/env python3
"""
🧠 Memory- & Vault-Studio v2 (Port 3004)
Vereint 4 Ansichten auf einer gemeinsamen Single-Source-of-Truth:
  1. 📌 Fakten & Systemregeln (agent_memory.db + Auto-Sync MEMORY.md)
  2. 📚 3-Ebenen Obsidian-Vault (Suche, Markdown-Editor, [[WikiLinks]] & Promote)
  3. 🕸️ Interaktiver 3-Ebenen Wissens-Graph (Grafische Darstellung aller Knoten & [[WikiLinks]])
  4. 📥 Drag-&-Drop Dokument- & Vision-OCR-Scanner (PyMuPDF4LLM / ODT / DOCX / CSV + qwen2.5vl:7b OCR)
"""

import base64
import datetime
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WORKSPACE_ROOT = Path("/home/clemi/Projekte/LLM").resolve()
AGENT_CFG_DIR = WORKSPACE_ROOT / "agent-cli" / "configs"
FACTS_DB_PATH = AGENT_CFG_DIR / "agent_memory.db"
FACTS_MD_PATH = AGENT_CFG_DIR / "MEMORY.md"

TWIN_ROOT = WORKSPACE_ROOT / "digital-twin-memory"
VAULT_DIR = (TWIN_ROOT / "vault").resolve()
INBOX_DIR = VAULT_DIR / "00_inbox_raw"
TWIN_DB_PATH = TWIN_ROOT / "configs" / "twin_memory.db"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")

sys.path.insert(0, str(TWIN_ROOT / "scripts"))
try:
    import ingest_to_markdown as ingester
except Exception:
    ingester = None

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

LAYER_DIRS = {
    1: VAULT_DIR / "01_fleeting_notes",
    2: VAULT_DIR / "02_literature_notes",
    3: VAULT_DIR / "03_permanent_brain",
}
LAYER_NAMES = {1: "fleeting", 2: "literature", 3: "permanent"}
LAYER_WEIGHTS = {1: 1.0, 2: 2.0, 3: 3.5}


# ==============================================================================
# 1. Fakten-Gedächtnis (agent_memory.db + MEMORY.md)
# ==============================================================================
def get_facts_db() -> sqlite3.Connection:
    AGENT_CFG_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(FACTS_DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS memories (
            key TEXT PRIMARY KEY,
            category TEXT NOT NULL DEFAULT 'allgemein',
            project TEXT NOT NULL DEFAULT 'global',
            content TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def sync_facts_markdown(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        "SELECT key, category, project, content, updated_at FROM memories ORDER BY category, key"
    ).fetchall()
    lines = [
        "# 🧠 Lokales Agenten-Langzeitgedächtnis (`MEMORY.md`)",
        "",
        "> Automatisch synchronisiert durch [`scripts/mcp_memory_bridge.py`](file:///home/clemi/Projekte/LLM/agent-cli/scripts/mcp_memory_bridge.py) & `Memory-Studio (:3004)`.  ",
        "> **VRAM-Verbrauch:** `0 MB` (SQLite + Markdown). Verfügbar in OpenCode via `/merke`, `/erinnere`, Open WebUI & `n8n`.",
        "",
        "| Schlüssel (`key`) | Kategorie | Projekt | Inhalt / Fakt | Aktualisiert |",
        "| :--- | :---: | :---: | :--- | :---: |",
    ]
    for r in rows:
        safe_content = str(r["content"]).replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{r['key']}` | `{r['category']}` | `{r['project']}` | {safe_content} | {r['updated_at']} |"
        )
    lines.append("")
    FACTS_MD_PATH.write_text("\n".join(lines), encoding="utf-8")


def list_facts(query: str = "") -> list[dict]:
    conn = get_facts_db()
    sql = "SELECT key, category, project, content, updated_at FROM memories WHERE 1=1"
    params = []
    if query.strip():
        q = f"%{query.strip()}%"
        sql += " AND (key LIKE ? OR content LIKE ? OR category LIKE ? OR project LIKE ?)"
        params.extend([q, q, q, q])
    sql += " ORDER BY updated_at DESC, key ASC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def upsert_fact(key: str, content: str, category: str = "allgemein", project: str = "global") -> dict:
    key = key.strip()
    if not key or not content.strip():
        raise ValueError("Schlüssel (key) und Inhalt dürfen nicht leer sein.")
    conn = get_facts_db()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    conn.execute(
        "INSERT OR REPLACE INTO memories (key, category, project, content, updated_at) VALUES (?, ?, ?, ?, ?)",
        (key, (category or "allgemein").strip(), (project or "global").strip(), content.strip(), now),
    )
    conn.commit()
    sync_facts_markdown(conn)
    conn.close()
    return {"status": "saved", "key": key, "updated_at": now}


def delete_fact(key: str) -> dict:
    conn = get_facts_db()
    cur = conn.execute("DELETE FROM memories WHERE key = ?", (key.strip(),))
    conn.commit()
    sync_facts_markdown(conn)
    conn.close()
    return {"status": "deleted" if cur.rowcount > 0 else "not_found", "key": key}


# ==============================================================================
# 2. 3-Ebenen Obsidian-Vault, Graph & Vision-OCR-Ingest
# ==============================================================================
def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text)
    ascii_str = norm.encode("ascii", "ignore").decode("ascii")
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", ascii_str).strip("_")
    return clean[:80] or "notiz"


def extract_wikilinks(text: str) -> list[str]:
    return sorted(set(re.findall(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]", text)))


def parse_frontmatter(md_text: str, default_layer: int) -> dict:
    meta = {"title": "", "brain_layer": default_layer, "status": "active", "tags": []}
    if md_text.startswith("---\n"):
        end_idx = md_text.find("\n---\n", 4)
        if end_idx != -1:
            for line in md_text[4:end_idx].splitlines():
                if ":" in line and not line.strip().startswith("-"):
                    k, v = line.split(":", 1)
                    k, v = k.strip(), v.strip().strip('"').strip("'")
                    if k == "title":
                        meta["title"] = v
                    elif k == "brain_layer":
                        try:
                            meta["brain_layer"] = int(v)
                        except ValueError:
                            pass
                    elif k == "status":
                        meta["status"] = v
                elif line.strip().startswith("- "):
                    meta["tags"].append(line.strip()[2:].strip().strip('"').strip("'"))
    return meta


def get_twin_db() -> sqlite3.Connection:
    TWIN_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    for d in LAYER_DIRS.values():
        d.mkdir(parents=True, exist_ok=True)
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(TWIN_DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            rel_path TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            brain_layer INTEGER NOT NULL,
            layer_name TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            tags TEXT NOT NULL DEFAULT '',
            wikilinks TEXT NOT NULL DEFAULT '',
            content TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
            rel_path, title, tags, content
        )
        """
    )
    conn.commit()
    return conn


def sync_vault_to_db() -> dict:
    conn = get_twin_db()
    conn.execute("DELETE FROM notes")
    conn.execute("DELETE FROM notes_fts")
    counts = {1: 0, 2: 0, 3: 0}
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    for layer_num, folder in LAYER_DIRS.items():
        if not folder.exists():
            continue
        md_files = []
        for root, _, files in os.walk(folder, followlinks=True):
            for fname in sorted(files):
                if fname.endswith(".md") and not fname.startswith("."):
                    md_files.append(Path(root) / fname)

        for md_file in sorted(md_files):
            rel_path = str(md_file.relative_to(VAULT_DIR))
            try:
                text = md_file.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            meta = parse_frontmatter(text, layer_num)
            title = meta["title"] or md_file.stem
            tags_str = ", ".join(meta["tags"])
            links_str = ", ".join(extract_wikilinks(text))

            conn.execute(
                """
                INSERT OR REPLACE INTO notes
                (rel_path, title, brain_layer, layer_name, status, tags, wikilinks, content, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (rel_path, title, layer_num, LAYER_NAMES[layer_num], meta["status"], tags_str, links_str, text, now),
            )
            conn.execute(
                "INSERT INTO notes_fts (rel_path, title, tags, content) VALUES (?, ?, ?, ?)",
                (rel_path, title, tags_str, text),
            )
            counts[layer_num] += 1

    conn.commit()
    conn.close()
    return {"synced_layers": counts, "total_notes": sum(counts.values())}


def build_graph_data() -> dict:
    """Erzeugt Knoten & Kanten für die interaktive Force-Directed Graph-Ansicht."""
    conn = get_twin_db()
    rows = conn.execute("SELECT rel_path, title, brain_layer, tags, wikilinks FROM notes").fetchall()
    conn.close()

    nodes = []
    by_stem: dict[str, str] = {}
    by_rel_no_ext: dict[str, str] = {}

    for r in rows:
        rp = r["rel_path"]
        no_ext = rp[:-3] if rp.endswith(".md") else rp
        stem = Path(rp).stem.lower()
        by_rel_no_ext[no_ext.lower()] = rp
        by_stem[stem] = rp
        nodes.append({
            "id": rp,
            "label": r["title"][:42],
            "layer": r["brain_layer"],
            "tags": r["tags"],
        })

    edges = []
    seen_edges = set()
    for r in rows:
        src = r["rel_path"]
        raw_links = [x.strip() for x in (r["wikilinks"] or "").split(",") if x.strip()]
        for lnk in raw_links:
            lnk_clean = lnk.lstrip("/").replace(".md", "").lower()
            target = by_rel_no_ext.get(lnk_clean) or by_stem.get(Path(lnk_clean).name.lower())
            if target and target != src:
                pair = tuple(sorted((src, target)))
                if pair not in seen_edges:
                    seen_edges.add(pair)
                    edges.append({"source": src, "target": target})

    return {"nodes": nodes, "edges": edges}


def search_vault(query: str = "", layer: int = 0, limit: int = 100) -> list[dict]:
    conn = get_twin_db()
    total = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    if total == 0:
        conn.close()
        sync_vault_to_db()
        conn = get_twin_db()

    sql = "SELECT rel_path, title, brain_layer, layer_name, status, tags, wikilinks, content, updated_at FROM notes WHERE 1=1"
    params = []
    q_clean = query.strip()
    if q_clean:
        ql = f"%{q_clean}%"
        sql += " AND (title LIKE ? OR content LIKE ? OR tags LIKE ? OR rel_path LIKE ?)"
        params.extend([ql, ql, ql, ql])
    if layer in (1, 2, 3):
        sql += " AND brain_layer = ?"
        params.append(layer)

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    results = []
    q_low = q_clean.lower()
    for r in rows:
        weight = LAYER_WEIGHTS.get(r["brain_layer"], 1.0)
        if q_low:
            c_low = r["content"].lower()
            occ = max(1, c_low.count(q_low))
            t_bonus = 3.0 if q_low in r["title"].lower() else 1.0
            score = round(occ * t_bonus * weight, 2)
        else:
            score = weight
        results.append({
            "rel_path": r["rel_path"],
            "title": r["title"],
            "brain_layer": r["brain_layer"],
            "layer_name": r["layer_name"],
            "status": r["status"],
            "tags": r["tags"],
            "wikilinks": r["wikilinks"],
            "score": score,
        })

    results.sort(key=lambda x: (x["score"], x["brain_layer"], x["title"]), reverse=True)
    return results[:limit]


def resolve_vault_note(rel_path: str) -> tuple[Path | None, bool]:
    clean_rel = rel_path.lstrip("/").replace("\\", "/")
    lexical = Path(os.path.normpath(str(VAULT_DIR / clean_rel)))
    if not str(lexical).startswith(str(VAULT_DIR) + os.sep):
        return None, False
    real = lexical.resolve()
    if not str(real).startswith(str(WORKSPACE_ROOT) + os.sep):
        return None, False
    is_writable = str(real).startswith(str(VAULT_DIR) + os.sep)
    return real, is_writable


def read_vault_note(rel_path: str) -> dict:
    real, is_writable = resolve_vault_note(rel_path)
    if real is None or not real.is_file():
        return {"error": f"Notiz nicht gefunden: {rel_path}"}
    text = real.read_text(encoding="utf-8", errors="replace")
    return {"rel_path": rel_path, "writable": is_writable, "wikilinks": extract_wikilinks(text), "content": text}


def create_vault_note(title: str, content: str, layer: int = 2, tags: str = "", parent_note: str = "") -> dict:
    if layer not in (1, 2, 3):
        layer = 2
    title = title.strip()
    if not title:
        raise ValueError("Titel darf nicht leer sein.")
    slug = slugify(title)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    date_prefix = datetime.datetime.now().strftime("%Y%m%d")
    folder = LAYER_DIRS[layer]
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{slug}.md"

    status_map = {1: "unprocessed", 2: "summarized", 3: "evergreen"}
    tag_list = [f"brain/layer{layer}"] + [t.strip() for t in tags.split(",") if t.strip()]
    tags_yaml = "\n".join(f'  - "{t}"' for t in dict.fromkeys(tag_list))
    parent_clean = parent_note[:-3] if parent_note.endswith(".md") else parent_note
    parent_yaml = f'["[[{parent_clean}]]"]' if parent_clean else "[]"
    parent_md = f"\n> **Abgeleitet aus Quelle:** [[{parent_clean}]]\n" if parent_clean else ""

    md_doc = f"""---
id: "{date_prefix}-{slug}"
title: "{title}"
brain_layer: {layer}
layer_name: "{LAYER_NAMES[layer]}"
status: "{status_map[layer]}"
parent_notes: {parent_yaml}
tags:
{tags_yaml}
created_at: "{now}"
updated_at: "{now}"
---

# {title}
{parent_md}
{content.strip()}
"""
    target.write_text(md_doc, encoding="utf-8")
    sync_vault_to_db()
    return {"status": "created", "rel_path": str(target.relative_to(VAULT_DIR)), "brain_layer": layer}


def save_vault_note(rel_path: str, content: str) -> dict:
    real, is_writable = resolve_vault_note(rel_path)
    if real is None or not real.is_file():
        raise ValueError("Zieldatei existiert nicht.")
    if not is_writable:
        raise ValueError("Verknüpftes System-Handbuch (Symlink außerhalb des Vaults) ist schreibgeschützt.")
    real.write_text(content, encoding="utf-8")
    sync_vault_to_db()
    return {"status": "updated", "rel_path": rel_path}


def run_vision_ocr_bytes(img_bytes: bytes, prompt_hint: str = "") -> str:
    b64 = base64.b64encode(img_bytes).decode("ascii")
    prompt = (
        "Extrahiere den gesamten sichtbaren Text, alle Tabellen (als Markdown-Tabelle) und wichtige Eckdaten "
        "(Datum, Beträge, Titel, Kernaussagen) präzise auf Deutsch als sauberes Obsidian-Markdown ohne Vorrede."
    )
    if prompt_hint.strip():
        prompt += f"\nZusatzhinweis: {prompt_hint.strip()}"
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps({
            "model": "qwen2.5vl:7b",
            "prompt": prompt,
            "images": [b64],
            "stream": False,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with OPENER.open(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("response", "").strip()


def ingest_uploaded_file(filename: str, raw_bytes: bytes, use_vision_ocr: bool = False, tags: str = "") -> dict:
    safe_name = re.sub(r"[^a-zA-Z0-9._äöüÄÖÜß-]+", "_", os.path.basename(filename)).strip("_") or "upload.bin"
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    inbox_path = INBOX_DIR / safe_name
    inbox_path.write_bytes(raw_bytes)

    ext = inbox_path.suffix.lower()
    method_used = "Standard-Parser (0 MB VRAM)"
    md_body = ""

    # 1. Bilddateien (.png, .jpg, .jpeg, .webp) -> immer Vision-OCR via qwen2.5vl:7b
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        method_used = "Vision-OCR (qwen2.5vl:7b)"
        md_body = run_vision_ocr_bytes(raw_bytes)
        res = create_vault_note(
            title=inbox_path.stem,
            content=f"> **Originaldatei:** `00_inbox_raw/{safe_name}` · **Methode:** `{method_used}`\n\n{md_body}",
            layer=1,
            tags=tags or "ingest,ocr,bild",
        )
        res["method"] = method_used
        return res

    # 2. PDF mit erzwungenem Vision-OCR oder gescanntes PDF
    if ext == ".pdf" and use_vision_ocr:
        with tempfile.TemporaryDirectory(dir="/tmp") as tmpd:
            subprocess.run(["pdftoppm", "-png", "-r", "150", "-l", "3", str(inbox_path), f"{tmpd}/page"], check=True, timeout=45)
            pages_out = []
            for idx, pimg in enumerate(sorted(Path(tmpd).glob("page*.png")), start=1):
                pages_out.append(f"## Seite {idx}\n\n" + run_vision_ocr_bytes(pimg.read_bytes()))
            md_body = "\n\n---\n\n".join(pages_out)
            method_used = "PDF Vision-OCR (qwen2.5vl:7b, bis 3 Seiten)"
        res = create_vault_note(
            title=inbox_path.stem,
            content=f"> **Originaldatei:** `00_inbox_raw/{safe_name}` · **Methode:** `{method_used}`\n\n{md_body}",
            layer=1,
            tags=tags or "ingest,ocr,pdf",
        )
        res["method"] = method_used
        return res

    # 3. Standard-Dokumente (.pdf, .odt, .docx, .csv, .tsv, .html, .txt, .md) via ingest_to_markdown.py
    if ingester is not None and ext in ingester.SUPPORTED_EXTENSIONS:
        out_md, _ = ingester.convert_file_to_markdown(inbox_path, copy_to_inbox=False)
        rel_p = str(out_md.relative_to(VAULT_DIR))
        # Falls PDF fast keinen Text enthielt (Scan-PDF), automatisch Vision-OCR als Fallback versuchen!
        txt_check = out_md.read_text(encoding="utf-8", errors="replace")
        if ext == ".pdf" and ("Konnte PDF" in txt_check or len(txt_check.strip()) < 260):
            try:
                return ingest_uploaded_file(filename, raw_bytes, use_vision_ocr=True, tags=tags)
            except Exception:
                pass
        sync_vault_to_db()
        return {"status": "created", "rel_path": rel_p, "brain_layer": 1, "method": "PyMuPDF4LLM / Struktur-Parser (0 MB VRAM)"}

    raise ValueError(f"Dateiformat '{ext}' wird nicht unterstützt (erlaubt: PDF, ODT, DOCX, CSV, HTML, TXT, MD, PNG, JPG, WEBP).")


def build_stats() -> dict:
    conn_f = get_facts_db()
    f_count = conn_f.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    cats = conn_f.execute("SELECT COUNT(DISTINCT category) FROM memories").fetchone()[0]
    last_up_row = conn_f.execute("SELECT MAX(updated_at) FROM memories").fetchone()
    last_up = (last_up_row[0] if last_up_row and last_up_row[0] else "—")
    conn_f.close()

    conn_t = get_twin_db()
    t_total = conn_t.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    if t_total == 0:
        conn_t.close()
        sync_vault_to_db()
        conn_t = get_twin_db()
        t_total = conn_t.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    l1 = conn_t.execute("SELECT COUNT(*) FROM notes WHERE brain_layer = 1").fetchone()[0]
    l2 = conn_t.execute("SELECT COUNT(*) FROM notes WHERE brain_layer = 2").fetchone()[0]
    l3 = conn_t.execute("SELECT COUNT(*) FROM notes WHERE brain_layer = 3").fetchone()[0]
    conn_t.close()

    inbox_cnt = len([p for p in INBOX_DIR.iterdir() if p.is_file() and not p.name.startswith(".")]) if INBOX_DIR.exists() else 0

    return {
        "facts_count": f_count,
        "facts_count_str": f"{f_count} Fakten & Regeln",
        "facts_categories_str": f"{cats} Kategorien · Sync MEMORY.md",
        "facts_last_updated": last_up,
        "vault_total": t_total,
        "vault_total_str": f"{t_total} Notizen indiziert",
        "layer1_str": f"{l1} Fleeting (1.0x)",
        "layer2_str": f"{l2} Literature (2.0x)",
        "layer3_str": f"{l3} Permanent (3.5x)",
        "inbox_str": f"{inbox_cnt} Dateien in 00_inbox_raw",
    }


HTML_STUDIO = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>🧠 Memory- & Vault-Studio · Graph & OCR</title>
  <style>
    :root {
      --bg:#0f172a; --panel:#1e293b; --panel2:#162032; --border:#334155;
      --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --green:#22c55e; --amber:#f59e0b; --purple:#a855f7; --red:#ef4444;
    }
    * { box-sizing:border-box; }
    body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); }
    .topbar {
      padding:12px 22px; background:var(--panel2); border-bottom:1px solid var(--border);
      display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;
    }
    .tabs { display:flex; gap:7px; flex-wrap:wrap; }
    .btn {
      cursor:pointer; background:var(--panel); color:var(--text); border:1px solid var(--border);
      padding:7px 12px; border-radius:8px; font-size:13px; font-weight:600; text-decoration:none; display:inline-flex; align-items:center; gap:6px;
    }
    .btn:hover { border-color:var(--accent); color:var(--accent); }
    .btn.active { background:rgba(56,189,248,0.18); border-color:var(--accent); color:var(--accent); }
    .btn-primary { background:rgba(56,189,248,0.16); border-color:rgba(56,189,248,0.5); color:var(--accent); }
    .btn-danger { background:rgba(239,68,68,0.14); border-color:rgba(239,68,68,0.45); color:#fca5a5; }
    .container { max-width:1380px; margin:0 auto; padding:18px 22px; }
    .card { background:var(--panel2); border:1px solid var(--border); border-radius:12px; padding:16px; margin-bottom:16px; }
    input, select, textarea {
      width:100%; padding:8px 11px; border-radius:7px; border:1px solid var(--border);
      background:var(--bg); color:var(--text); font-size:13.5px; font-family:inherit;
    }
    textarea { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; line-height:1.5; resize:vertical; }
    .fact-item {
      background:var(--panel2); border:1px solid var(--border); border-radius:10px; padding:14px; margin-bottom:10px;
      display:flex; justify-content:space-between; gap:16px; align-items:flex-start;
    }
    .tag { font-size:11.5px; padding:2px 8px; border-radius:999px; background:var(--panel); color:var(--accent); border:1px solid var(--border); }
    .vault-split { display:grid; grid-template-columns:350px 1fr; gap:16px; min-height:72vh; }
    @media (max-width: 920px) { .vault-split { grid-template-columns:1fr; } }
    .note-list { max-height:72vh; overflow-y:auto; padding-right:4px; }
    .note-row { padding:9px 11px; border:1px solid var(--border); border-radius:8px; margin-bottom:7px; cursor:pointer; background:var(--panel2); }
    .note-row:hover, .note-row.sel { border-color:var(--accent); background:rgba(56,189,248,0.1); }
    .l-badge { font-size:11px; font-weight:700; padding:2px 7px; border-radius:999px; }
    .l1 { background:rgba(148,163,184,0.2); color:#cbd5e1; }
    .l2 { background:rgba(245,158,11,0.2); color:#fcd34d; }
    .l3 { background:rgba(168,85,247,0.22); color:#d8b4fe; }
    .md-view { line-height:1.62; }
    .md-view h1, .md-view h2, .md-view h3 { border-bottom:1px solid var(--border); padding-bottom:5px; }
    .md-view pre { background:#0b1120; padding:12px; border-radius:8px; border:1px solid var(--border); overflow-x:auto; }
    .md-view code { background:#0b1120; padding:2px 5px; border-radius:4px; font-family:ui-monospace,monospace; }
    .md-view table { width:100%; border-collapse:collapse; margin:12px 0; }
    .md-view th, .md-view td { border:1px solid var(--border); padding:7px 10px; text-align:left; }
    .wikilink { color:#c084fc; font-weight:600; cursor:pointer; text-decoration:underline; }
    #graphCanvas {
      width:100%; height:70vh; background:radial-gradient(circle at center, #162032 0%, #090d16 100%);
      border-radius:10px; border:1px solid var(--border); cursor:grab; display:block;
    }
    .dropzone {
      border:2px dashed var(--accent); border-radius:14px; padding:42px 24px; text-align:center;
      background:rgba(56,189,248,0.05); cursor:pointer; transition:background 0.2s;
    }
    .dropzone.dragover { background:rgba(56,189,248,0.18); }
  </style>
</head>
<body>
  <div class="topbar">
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      <a class="btn" href="http://127.0.0.1:3001">⬅ KI-Cockpit (:3001)</a>
      <strong style="font-size:15.5px;">🧠 Gedächtnis- & 3-Ebenen-Vault-Studio</strong>
      <span id="statsSummary" style="font-size:12px;color:var(--muted);">Lade...</span>
    </div>
    <div class="tabs">
      <button class="btn active" id="tabBtn_facts" onclick="switchTab('facts')">📌 Fakten (MEMORY.md)</button>
      <button class="btn" id="tabBtn_vault" onclick="switchTab('vault')">📚 3-Ebenen-Vault</button>
      <button class="btn" id="tabBtn_graph" onclick="switchTab('graph')">🕸️ Wissens-Graph</button>
      <button class="btn" id="tabBtn_ingest" onclick="switchTab('ingest')">📥 Dokument- & OCR-Scanner</button>
      <a class="btn btn-primary" href="http://127.0.0.1:3002/view?file=docs/03g_GEDAECHTNIS_UND_OBSIDIAN_VAULT_PRAXISGUIDE.md" target="_blank">📘 Praxis-Anleitung</a>
    </div>
  </div>

  <!-- 1. FAKTEN -->
  <div class="container" id="view_facts">
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h4 style="margin:0;" id="factFormTitle">➕ Neuen Fakt / Systemregel speichern oder bestehenden Key aktualisieren</h4>
        <button class="btn" onclick="clearFactForm()">Formular leeren</button>
      </div>
      <div style="display:grid;grid-template-columns:2fr 1fr 1fr;gap:10px;margin-bottom:10px;">
        <input id="fKey" placeholder="Schlüssel (z. B. n8n-port oder projekt-ziel)"/>
        <input id="fCat" placeholder="Kategorie (architektur, konvention, präferenz)" value="allgemein"/>
        <input id="fProj" placeholder="Projekt (global, agent-cli)" value="global"/>
      </div>
      <textarea id="fContent" rows="3" placeholder="Fakt, Regel oder Entscheidung (wird sofort in agent_memory.db + MEMORY.md synchronisiert)..."></textarea>
      <div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
        <input id="fSearch" style="max-width:360px;" placeholder="🔍 Gespeicherte Fakten filtern..." oninput="loadFacts()"/>
        <button class="btn btn-primary" onclick="saveFact()">💾 Fakt speichern & MEMORY.md synchronisieren</button>
      </div>
    </div>
    <div id="factsList"></div>
  </div>

  <!-- 2. VAULT EDITOR -->
  <div class="container" id="view_vault" style="display:none;">
    <div class="card" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
      <input id="vSearch" style="flex:1;min-width:220px;" placeholder="🔍 Volltextsuche über alle 3 Gehirn-Ebenen (Ebene 3 = 3.5x Priorität)..." oninput="loadVaultNotes()"/>
      <select id="vLayer" style="width:210px;" onchange="loadVaultNotes()">
        <option value="0">Alle Ebenen (Gewichtet)</option>
        <option value="3">🟣 Ebene 3: Permanent (3.5x)</option>
        <option value="2">🟠 Ebene 2: Literature (2.0x)</option>
        <option value="1">⚪ Ebene 1: Fleeting (1.0x)</option>
      </select>
      <button class="btn btn-primary" onclick="openNewNoteForm()">➕ Neue Notiz</button>
      <button class="btn" onclick="reindexVault()" id="reindexBtn">🔄 FTS5-Index Sync</button>
    </div>
    <div class="vault-split">
      <div class="note-list" id="vaultList"></div>
      <div class="card" id="notePane" style="margin-bottom:0;">
        <div style="color:var(--muted);">Wähle links eine Notiz zum Lesen, Bearbeiten oder Befördern – oder klicke im <strong>🕸️ Wissens-Graph</strong> auf einen Knoten!</div>
      </div>
    </div>
  </div>

  <!-- 3. INTERAKTIVER WISSENS-GRAPH -->
  <div class="container" id="view_graph" style="display:none;">
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <div>
          <strong>🕸️ Grafischer 3-Ebenen Obsidian-Wissens-Graph</strong>
          <span style="color:var(--muted);font-size:12.5px;margin-left:10px;">🟣 Ebene 3 (Kernwissen 3.5x) · 🟠 Ebene 2 (Literature 2.0x) · ⚪ Ebene 1 (Fleeting 1.0x) — Klick auf Knoten öffnet Notiz!</span>
        </div>
        <div style="display:flex;gap:8px;align-items:center;">
          <input id="gFilter" style="width:220px;" placeholder="🔍 Knoten hervorheben..." oninput="drawGraph()"/>
          <button class="btn" onclick="initGraph()">🔄 Layout neu anordnen</button>
        </div>
      </div>
      <canvas id="graphCanvas"></canvas>
    </div>
  </div>

  <!-- 4. DOKUMENT- & VISION-OCR-SCANNER -->
  <div class="container" id="view_ingest" style="display:none;">
    <div class="card">
      <h3 style="margin:0 0 6px;">📥 Dokument-, PDF-, Office- & Vision-OCR-Scanner (Direktimport nach Ebene 1)</h3>
      <p style="margin:0 0 14px;color:var(--muted);font-size:13.5px;">
        Legt die Originaldatei in <code>vault/00_inbox_raw/</code> ab, konvertiert Text/Tabellen in sauberes Obsidian-Markdown in <code>vault/01_fleeting_notes/</code> und aktualisiert sofort den FTS5-Suchindex.
      </p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px;">
        <input id="ingTags" placeholder="Optionale Tags (kommagetrennt, z. B. rechnung, vertrag, studium)" value="ingest"/>
        <label style="display:flex;align-items:center;gap:8px;background:var(--bg);padding:8px 12px;border-radius:7px;border:1px solid var(--border);cursor:pointer;font-size:13px;">
          <input type="checkbox" id="ingOcr" style="width:auto;"/>
          <span>👁️ Vision-OCR mit <code>qwen2.5vl:7b</code> erzwingen (für gescannte PDFs / Fotos / Belege)</span>
        </label>
      </div>
      <div class="dropzone" id="dropzone" onclick="document.getElementById('fileInput').click()">
        <div style="font-size:32px;margin-bottom:8px;">📄 ➔ 🧠</div>
        <strong style="font-size:15px;">Dateien hierher ziehen oder klicken zum Auswählen</strong>
        <div style="color:var(--muted);font-size:13px;margin-top:6px;">Unterstützt: <code>.pdf</code>, <code>.odt</code>, <code>.docx</code>, <code>.csv</code>, <code>.html</code>, <code>.txt</code>, <code>.md</code> (0 MB VRAM) sowie Bilder/Scans <code>.png</code>, <code>.jpg</code>, <code>.webp</code> (`qwen2.5vl:7b` Vision-OCR)</div>
        <input type="file" id="fileInput" style="display:none;" onchange="handleFiles(this.files)"/>
      </div>
      <div id="ingestStatus" style="margin-top:14px;font-size:13.5px;color:var(--muted);">Bereit für Datei-Import.</div>
    </div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <script>
    let currentNote = null;
    let graphNodes = [], graphEdges = [], graphAnim = null;
    let camX = 0, camY = 0, camScale = 1, dragNode = null, isPanning = false, lastMX = 0, lastMY = 0;

    async function loadStats() {
      const r = await fetch('/api/stats');
      const d = await r.json();
      document.getElementById('statsSummary').textContent =
        `${d.facts_count_str} · ${d.vault_total_str} (${d.layer3_str} · ${d.layer2_str} · ${d.layer1_str})`;
    }

    function switchTab(t) {
      ['facts','vault','graph','ingest'].forEach(k => {
        document.getElementById('view_' + k).style.display = (k === t) ? 'block' : 'none';
        document.getElementById('tabBtn_' + k).classList.toggle('active', k === t);
      });
      if (t === 'facts') loadFacts();
      if (t === 'vault') loadVaultNotes();
      if (t === 'graph') initGraph();
    }

    function esc(s) {
      return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }

    // --- 1. FAKTEN ---
    async function loadFacts() {
      const q = document.getElementById('fSearch').value;
      const r = await fetch('/api/facts?q=' + encodeURIComponent(q));
      const items = await r.json();
      document.getElementById('factsList').innerHTML = items.map(it => `
        <div class="fact-item">
          <div style="flex:1;">
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px;">
              <strong style="color:var(--accent);font-family:ui-monospace,monospace;">${esc(it.key)}</strong>
              <span class="tag">${esc(it.category)}</span>
              <span class="tag">${esc(it.project)}</span>
              <span style="font-size:12px;color:var(--muted);">${esc(it.updated_at)}</span>
            </div>
            <div style="font-size:13.5px;line-height:1.5;white-space:pre-wrap;">${esc(it.content)}</div>
          </div>
          <div style="display:flex;gap:6px;">
            <button class="btn" onclick='editFact(${JSON.stringify(it).replace(/'/g,"&#39;")})'>✏️ Edit</button>
            <button class="btn btn-danger" onclick='removeFact(${JSON.stringify(it.key)})'>🗑️</button>
          </div>
        </div>
      `).join('') || '<div style="color:var(--muted);">Keine Einträge gefunden.</div>';
    }

    function editFact(it) {
      document.getElementById('fKey').value = it.key;
      document.getElementById('fCat').value = it.category;
      document.getElementById('fProj').value = it.project;
      document.getElementById('fContent').value = it.content;
      document.getElementById('factFormTitle').textContent = '✏️ Fakt aktualisieren: ' + it.key;
      window.scrollTo({top:0, behavior:'smooth'});
    }

    function clearFactForm() {
      document.getElementById('fKey').value = '';
      document.getElementById('fContent').value = '';
      document.getElementById('factFormTitle').textContent = '➕ Neuen Fakt / Systemregel speichern';
    }

    async function saveFact() {
      const payload = {
        key: document.getElementById('fKey').value,
        category: document.getElementById('fCat').value,
        project: document.getElementById('fProj').value,
        content: document.getElementById('fContent').value,
      };
      if (!payload.key.trim() || !payload.content.trim()) return alert('Bitte Schlüssel und Inhalt ausfüllen.');
      await fetch('/api/facts', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
      clearFactForm();
      loadFacts();
      loadStats();
    }

    async function removeFact(key) {
      if (!confirm('Fakt "' + key + '" wirklich löschen?')) return;
      await fetch('/api/facts?key=' + encodeURIComponent(key), {method:'DELETE'});
      loadFacts();
      loadStats();
    }

    // --- 2. VAULT ---
    async function loadVaultNotes() {
      const q = document.getElementById('vSearch').value;
      const layer = document.getElementById('vLayer').value;
      const r = await fetch(`/api/vault/notes?q=${encodeURIComponent(q)}&layer=${layer}`);
      const notes = await r.json();
      document.getElementById('vaultList').innerHTML = notes.map(n => `
        <div class="note-row ${currentNote && currentNote.rel_path === n.rel_path ? 'sel' : ''}" onclick='openNote(${JSON.stringify(n.rel_path)})'>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
            <strong style="font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(n.title)}</strong>
            <span class="l-badge l${n.brain_layer}">L${n.brain_layer} · ${n.score}</span>
          </div>
          <div style="font-size:11.5px;color:var(--muted);margin-top:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(n.rel_path)}</div>
        </div>
      `).join('') || '<div style="color:var(--muted);padding:10px;">Keine Notizen gefunden.</div>';
    }

    async function openNote(relPath) {
      const r = await fetch('/api/vault/note?path=' + encodeURIComponent(relPath));
      const d = await r.json();
      if (d.error) return alert(d.error);
      currentNote = d;
      switchTab('vault');
      renderNoteView(false);
    }

    function renderMarkdownWithWikilinks(md) {
      let body = md;
      if (md.startsWith('---\\n')) {
        const idx = md.indexOf('\\n---\\n', 4);
        if (idx !== -1) body = md.slice(idx + 5);
      }
      const linked = body.replace(/\\[\\[([^\\]|#]+)(?:[|#]([^\\]]+))?\\]\\]/g, (_, target, label) => {
        const txt = label || target;
        return `<span class="wikilink" onclick="jumpWikiLink('${esc(target).replace(/'/g,"")}')">[[${esc(txt)}]]</span>`;
      });
      return window.marked ? marked.parse(linked) : '<pre>' + esc(body) + '</pre>';
    }

    async function jumpWikiLink(target) {
      const term = target.split('/').pop();
      document.getElementById('vSearch').value = term;
      const r = await fetch(`/api/vault/notes?q=${encodeURIComponent(term)}&layer=0`);
      const list = await r.json();
      if (list.length > 0) openNote(list[0].rel_path);
    }

    function renderNoteView(editMode) {
      const pane = document.getElementById('notePane');
      const roBadge = currentNote.writable ? '' : '<span class="tag" style="color:#fcd34d;">🔗 Verknüpftes System-Handbuch (Read-Only)</span>';
      if (!editMode) {
        pane.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;border-bottom:1px solid var(--border);padding-bottom:12px;margin-bottom:14px;">
            <div><code style="font-size:12.5px;color:var(--muted);">${esc(currentNote.rel_path)}</code> ${roBadge}</div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              ${currentNote.writable ? '<button class="btn btn-primary" onclick="renderNoteView(true)">✏️ Markdown bearbeiten</button>' : ''}
              <button class="btn" onclick="openPromoteForm(2)">⬆️ Nach Ebene 2</button>
              <button class="btn" onclick="openPromoteForm(3)">🟣 Nach Ebene 3 (Kernwissen)</button>
            </div>
          </div>
          <div class="md-view">${renderMarkdownWithWikilinks(currentNote.content)}</div>
        `;
      } else {
        pane.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <strong>✏️ Bearbeite: <code>${esc(currentNote.rel_path)}</code></strong>
            <div style="display:flex;gap:8px;">
              <button class="btn" onclick="renderNoteView(false)">Abbrechen</button>
              <button class="btn btn-primary" onclick="saveEditedNote()">💾 Änderungen speichern</button>
            </div>
          </div>
          <textarea id="editNoteArea" rows="24">${esc(currentNote.content)}</textarea>
        `;
      }
    }

    async function saveEditedNote() {
      const content = document.getElementById('editNoteArea').value;
      const r = await fetch('/api/vault/note', {
        method:'PUT',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({rel_path: currentNote.rel_path, content})
      });
      const d = await r.json();
      if (d.error) return alert(d.error);
      await openNote(currentNote.rel_path);
      loadStats();
    }

    function openNewNoteForm(prefillTitle='', prefillLayer=2, prefillParent='', prefillBody='') {
      document.getElementById('notePane').innerHTML = `
        <h4 style="margin:0 0 12px;">➕ Neue Obsidian-Notiz im 3-Ebenen-Gehirn anlegen</h4>
        <div style="display:grid;grid-template-columns:2fr 1fr;gap:10px;margin-bottom:10px;">
          <input id="nnTitle" placeholder="Titel der Notiz" value="${esc(prefillTitle)}"/>
          <select id="nnLayer">
            <option value="1" ${prefillLayer===1?'selected':''}>⚪ Ebene 1: Fleeting (Rohnotiz)</option>
            <option value="2" ${prefillLayer===2?'selected':''}>🟠 Ebene 2: Literature (Exzerpt · 2.0x)</option>
            <option value="3" ${prefillLayer===3?'selected':''}>🟣 Ebene 3: Permanent Brain (3.5x)</option>
          </select>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
          <input id="nnTags" placeholder="Tags (kommagetrennt, z. B. rocm, architektur)"/>
          <input id="nnParent" placeholder="Optionale Quell-Notiz für [[WikiLink]]" value="${esc(prefillParent)}"/>
        </div>
        <textarea id="nnBody" rows="16" placeholder="Markdown-Inhalt (nutze [[Konzept]] für automatische Obsidian-WikiLinks)...">${esc(prefillBody)}</textarea>
        <div style="margin-top:10px;display:flex;justify-content:flex-end;gap:8px;">
          <button class="btn btn-primary" onclick="createNote()">💾 Notiz anlegen & FTS5 indizieren</button>
        </div>
      `;
    }

    function openPromoteForm(targetLayer) {
      if (!currentNote) return;
      const stem = currentNote.rel_path.split('/').pop().replace(/\\.md$/,'');
      const suffix = targetLayer === 3 ? 'Kernwissen' : 'Exzerpt';
      openNewNoteForm(`${stem}_${suffix}`, targetLayer, currentNote.rel_path.replace(/\\.md$/,''), currentNote.content);
    }

    async function createNote() {
      const payload = {
        title: document.getElementById('nnTitle').value,
        layer: parseInt(document.getElementById('nnLayer').value, 10),
        tags: document.getElementById('nnTags').value,
        parent_note: document.getElementById('nnParent').value,
        content: document.getElementById('nnBody').value,
      };
      if (!payload.title.trim()) return alert('Bitte einen Titel eingeben.');
      const r = await fetch('/api/vault/note', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(payload)
      });
      const d = await r.json();
      if (d.error) return alert(d.error);
      await loadStats();
      await openNote(d.rel_path);
    }

    async function reindexVault() {
      const btn = document.getElementById('reindexBtn');
      btn.textContent = '⏳ Synchronisiere...';
      await fetch('/api/vault/reindex', {method:'POST'});
      btn.textContent = '✅ Synchronisiert!';
      setTimeout(() => btn.textContent = '🔄 FTS5-Index Sync', 1400);
      loadVaultNotes();
      loadStats();
    }

    // --- 3. INTERAKTIVER WISSENS-GRAPH ---
    async function initGraph() {
      const canvas = document.getElementById('graphCanvas');
      const rect = canvas.getBoundingClientRect();
      canvas.width = rect.width * window.devicePixelRatio;
      canvas.height = rect.height * window.devicePixelRatio;

      const r = await fetch('/api/vault/graph');
      const g = await r.json();
      const w = rect.width, h = rect.height;
      camX = 0; camY = 0; camScale = 1;

      const idxMap = {};
      graphNodes = g.nodes.map((n, i) => {
        const ring = n.layer === 3 ? 0.22 : (n.layer === 2 ? 0.36 : 0.45);
        const ang = (2 * Math.PI * i) / Math.max(1, g.nodes.length);
        const obj = {
          ...n,
          x: w/2 + Math.cos(ang) * w * ring + (Math.random()-0.5)*40,
          y: h/2 + Math.sin(ang) * h * ring + (Math.random()-0.5)*40,
          vx: 0, vy: 0,
          r: n.layer === 3 ? 9 : (n.layer === 2 ? 7 : 5.5),
        };
        idxMap[n.id] = obj;
        return obj;
      });
      graphEdges = g.edges.map(e => ({ s: idxMap[e.source], t: idxMap[e.target] })).filter(e => e.s && e.t);

      // Kurze Physik-Relaxation (120 Schritte)
      for (let step = 0; step < 120; step++) {
        for (let i = 0; i < graphNodes.length; i++) {
          for (let j = i + 1; j < graphNodes.length; j++) {
            const a = graphNodes[i], b = graphNodes[j];
            let dx = b.x - a.x, dy = b.y - a.y;
            let dist2 = dx*dx + dy*dy + 1;
            let f = 1400 / dist2;
            a.vx -= dx * f * 0.02; a.vy -= dy * f * 0.02;
            b.vx += dx * f * 0.02; b.vy += dy * f * 0.02;
          }
        }
        for (const e of graphEdges) {
          let dx = e.t.x - e.s.x, dy = e.t.y - e.s.y;
          let dist = Math.sqrt(dx*dx + dy*dy) || 1;
          let diff = (dist - 110) * 0.015;
          e.s.vx += (dx/dist)*diff; e.s.vy += (dy/dist)*diff;
          e.t.vx -= (dx/dist)*diff; e.t.vy -= (dy/dist)*diff;
        }
        for (const n of graphNodes) {
          n.vx += (w/2 - n.x) * 0.004;
          n.vy += (h/2 - n.y) * 0.004;
          n.x += n.vx; n.y += n.vy;
          n.vx *= 0.78; n.vy *= 0.78;
        }
      }
      drawGraph();
    }

    function drawGraph() {
      const canvas = document.getElementById('graphCanvas');
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      const dpr = window.devicePixelRatio || 1;
      ctx.save();
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.scale(dpr, dpr);
      ctx.translate(camX, camY);
      ctx.scale(camScale, camScale);

      const q = (document.getElementById('gFilter').value || '').toLowerCase();

      ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
      ctx.lineWidth = 1.2;
      for (const e of graphEdges) {
        ctx.beginPath();
        ctx.moveTo(e.s.x, e.s.y);
        ctx.lineTo(e.t.x, e.t.y);
        ctx.stroke();
      }

      for (const n of graphNodes) {
        const match = !q || n.label.toLowerCase().includes(q) || n.id.toLowerCase().includes(q);
        ctx.globalAlpha = match ? 1.0 : 0.2;
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
        ctx.fillStyle = n.layer === 3 ? '#a855f7' : (n.layer === 2 ? '#f59e0b' : '#94a3b8');
        ctx.fill();
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 1.5;
        ctx.stroke();

        ctx.fillStyle = '#e2e8f0';
        ctx.font = '11px system-ui, sans-serif';
        ctx.fillText(n.label, n.x + n.r + 4, n.y + 3.5);
      }
      ctx.restore();
    }

    (function bindGraphEvents() {
      const canvas = document.getElementById('graphCanvas');
      canvas.addEventListener('wheel', (ev) => {
        ev.preventDefault();
        const factor = ev.deltaY < 0 ? 1.12 : 0.89;
        camScale = Math.max(0.35, Math.min(3.5, camScale * factor));
        drawGraph();
      });
      canvas.addEventListener('mousedown', (ev) => {
        const rect = canvas.getBoundingClientRect();
        const mx = (ev.clientX - rect.left - camX) / camScale;
        const my = (ev.clientY - rect.top - camY) / camScale;
        dragNode = graphNodes.find(n => Math.hypot(n.x - mx, n.y - my) <= n.r + 5) || null;
        isPanning = !dragNode;
        lastMX = ev.clientX; lastMY = ev.clientY;
        canvas.dataset.moved = '0';
      });
      window.addEventListener('mousemove', (ev) => {
        if (!dragNode && !isPanning) return;
        const dx = ev.clientX - lastMX, dy = ev.clientY - lastMY;
        if (Math.abs(dx) + Math.abs(dy) > 3) canvas.dataset.moved = '1';
        if (dragNode) {
          dragNode.x += dx / camScale; dragNode.y += dy / camScale;
        } else if (isPanning) {
          camX += dx; camY += dy;
        }
        lastMX = ev.clientX; lastMY = ev.clientY;
        drawGraph();
      });
      window.addEventListener('mouseup', () => {
        if (dragNode && canvas.dataset.moved === '0') {
          openNote(dragNode.id);
        }
        dragNode = null; isPanning = false;
      });
    })();

    // --- 4. DRAG & DROP INGEST & VISION-OCR ---
    const dz = document.getElementById('dropzone');
    dz.addEventListener('dragover', (e) => { e.preventDefault(); dz.classList.add('dragover'); });
    dz.addEventListener('dragleave', () => dz.classList.remove('dragover'));
    dz.addEventListener('drop', (e) => { e.preventDefault(); dz.classList.remove('dragover'); handleFiles(e.dataTransfer.files); });

    async function handleFiles(files) {
      if (!files || !files.length) return;
      const f = files[0];
      const st = document.getElementById('ingestStatus');
      const ocr = document.getElementById('ingOcr').checked;
      const tags = document.getElementById('ingTags').value;
      st.innerHTML = `⏳ Verarbeite <strong>${esc(f.name)}</strong> (${(f.size/1024).toFixed(1)} KB)${ocr ? ' mit Vision-OCR (qwen2.5vl:7b)' : ''}...`;

      const buf = await f.arrayBuffer();
      const b64 = btoa(new Uint8Array(buf).reduce((acc, byte) => acc + String.fromCharCode(byte), ''));
      const r = await fetch('/api/vault/ingest', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ filename: f.name, data_b64: b64, use_vision_ocr: ocr, tags }),
      });
      const d = await r.json();
      if (d.error) {
        st.innerHTML = `❌ Fehler: ${esc(d.error)}`;
        return;
      }
      st.innerHTML = `✅ Importiert nach <code>${esc(d.rel_path)}</code> via <strong>${esc(d.method)}</strong>!`;
      await loadStats();
      setTimeout(() => openNote(d.rel_path), 700);
    }

    // Start-Tab anhand URL
    const params = new URLSearchParams(location.search);
    loadStats();
    const startTab = params.get('tab') || 'facts';
    if (params.get('layer')) document.getElementById('vLayer').value = params.get('layer');
    switchTab(['facts','vault','graph','ingest'].includes(startTab) ? startTab : 'facts');
    if (startTab === 'vault' && params.get('action') === 'new') {
      setTimeout(() => openNewNoteForm('', parseInt(params.get('layer')||'2', 10)), 150);
    }
  </script>
</body>
</html>
"""


class StudioHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        return json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path in ("/api/stats", "/health"):
            self._send_json(200, build_stats())
            return
        if parsed.path == "/api/facts":
            self._send_json(200, list_facts(qs.get("q", [""])[0]))
            return
        if parsed.path == "/api/vault/notes":
            self._send_json(200, search_vault(qs.get("q", [""])[0], int(qs.get("layer", ["0"])[0])))
            return
        if parsed.path == "/api/vault/note":
            self._send_json(200, read_vault_note(qs.get("path", [""])[0]))
            return
        if parsed.path == "/api/vault/graph":
            self._send_json(200, build_graph_data())
            return

        payload = HTML_STUDIO.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        try:
            if parsed.path == "/api/facts":
                body = self._read_json()
                self._send_json(200, upsert_fact(body.get("key", ""), body.get("content", ""), body.get("category", "allgemein"), body.get("project", "global")))
                return
            if parsed.path == "/api/vault/note":
                body = self._read_json()
                self._send_json(200, create_vault_note(body.get("title", ""), body.get("content", ""), int(body.get("layer", 2)), body.get("tags", ""), body.get("parent_note", "")))
                return
            if parsed.path == "/api/vault/ingest":
                body = self._read_json()
                raw_bytes = base64.b64decode(body.get("data_b64", ""))
                self._send_json(200, ingest_uploaded_file(body.get("filename", "upload.txt"), raw_bytes, bool(body.get("use_vision_ocr", False)), str(body.get("tags", ""))))
                return
            if parsed.path == "/api/vault/reindex":
                self._send_json(200, sync_vault_to_db())
                return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(404, {"error": "not found"})

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        try:
            if parsed.path == "/api/vault/note":
                body = self._read_json()
                self._send_json(200, save_vault_note(body.get("rel_path", ""), body.get("content", "")))
                return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(404, {"error": "not found"})

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/api/facts":
            self._send_json(200, delete_fact(qs.get("key", [""])[0]))
            return
        self._send_json(404, {"error": "not found"})

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 3004), StudioHandler)
    server.serve_forever()
