#!/usr/bin/env python3
"""
Gehärteter Read-Only Dokumentations- & YAML-Viewer für das KI-Cockpit (Port 3002).
Rendert alle lokalen Markdown-Handbücher (inkl. Tabellen & Mermaid), Modelfiles und
docker-compose.yml / YAML-Konfigurationen im Dark-Slate-Design passend zu Homepage.
Blockiert strikt .env / Secret-Dateien und Path-Traversal.
"""

import glob
import html
import json
import os
import posixpath
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

WORKSPACE = os.path.realpath(os.environ.get("WORKSPACE_ROOT", "/workspace"))
HOST_PREFIX = "/home/clemi/Projekte/LLM"

ALLOWED_EXTENSIONS = {
    ".md", ".yaml", ".yml", ".json", ".csv", ".txt", ".conf", ".service", ".example"
}
BLOCKED_SUBSTRINGS = (".env", "secret", "token", ".key", ".pem", "id_rsa", ".db", ".sqlite")


def is_safe_file(rel_path: str) -> tuple[bool, str]:
    clean_rel = rel_path.lstrip("/").replace("\\", "/")
    if not clean_rel:
        clean_rel = "docs/README.md"

    candidate = os.path.join(WORKSPACE, clean_rel)
    real_target = os.path.realpath(candidate)

    if not (real_target == WORKSPACE or real_target.startswith(WORKSPACE + os.sep)):
        return False, ""
    if not os.path.isfile(real_target):
        return False, ""

    base = os.path.basename(clean_rel)
    base_lower = base.lower()

    # Erlaube .env.example, blockiere echte .env oder Secrets
    if not base_lower.endswith(".env.example"):
        for bad in BLOCKED_SUBSTRINGS:
            if bad in base_lower:
                return False, ""

    _, ext = os.path.splitext(base_lower)
    if ext not in ALLOWED_EXTENSIONS and not base.startswith("Modelfile"):
        return False, ""

    return True, real_target


def build_sidebar_catalog() -> list[dict]:
    groups = []

    # 1. Zentrale Übersichten
    overview_files = [
        ("README.md", "🏠 Projekt-Dashboard (README.md)"),
        ("MODELLWAHL.md", "👑 Modellwahl & Speed-Matrix"),
        ("KOMPAKT_SPICKZETTEL_UND_USE_CASES.md", "⚡ 1-Seiten-Spickzettel & Remote"),
        ("SYSTEM_LANDKARTE_UND_TOOL_MATRIX.md", "🗺️ System-Landkarte & Tool-Matrix"),
        ("STRUKTUR.md", "🌳 Verzeichnis- & Port-Struktur"),
        ("TODO_IDEEN.md", "☑️ Offene TODOs & Ausbau-Liste"),
        ("PROJEKTIDEEN.md", "💡 50 Lokale KI-Projektideen"),
    ]
    ov_items = [{"path": p, "label": lbl} for p, lbl in overview_files if is_safe_file(p)[0]]
    if ov_items:
        groups.append({"title": "⭐ Zentrale Übersichten", "items": ov_items})

    # 2. Thematische Handbücher aus docs/
    docs_dir = os.path.join(WORKSPACE, "docs")
    if os.path.isdir(docs_dir):
        doc_entries = []
        for entry in sorted(os.listdir(docs_dir)):
            rel = f"docs/{entry}"
            if is_safe_file(rel)[0]:
                doc_entries.append({"path": rel, "label": entry})
        if doc_entries:
            groups.append({"title": "📚 Handbücher (docs/ 00–05)", "items": doc_entries})

    # 3. Alle wichtigen YAML, Docker-Compose & Config-Dateien
    yaml_candidates = [
        ("ki-cockpit/docker-compose.yml", "ki-cockpit / docker-compose.yml"),
        ("ki-cockpit/dockge/docker-compose.yml", "dockge / docker-compose.yml"),
        ("n8n-automation/docker-compose.yml", "n8n-automation / docker-compose.yml"),
        ("3d-cad-studio/docker-compose.yml", "3d-cad-studio / docker-compose.yml"),
        ("3d-cad-studio/blender-studio/docker-compose.yml", "blender-studio / docker-compose.yml"),
        ("ki-cockpit/configs/homepage/services.yaml", "ki-cockpit / services.yaml"),
        ("ki-cockpit/configs/homepage/settings.yaml", "ki-cockpit / settings.yaml"),
        ("ki-cockpit/configs/homepage/bookmarks.yaml", "ki-cockpit / bookmarks.yaml"),
        ("ki-cockpit/configs/homepage/widgets.yaml", "ki-cockpit / widgets.yaml"),
        ("ollama-zugriff/open-webui/docker-compose.yml", "open-webui / docker-compose.yml"),
        ("ollama-zugriff/searxng/docker-compose.yml", "searxng / docker-compose.yml"),
        ("ollama-zugriff/tunnel/docker-compose.yml", "cloudflared / docker-compose.yml"),
        ("llm-optimierungen/docker-compose.llama-swap.yml", "llama-swap / docker-compose.yml"),
        ("llm-optimierungen/configs/llama-swap/config.yaml", "llama-swap / config.yaml"),
        ("llm-optimierungen/docker-compose.mcpo.yml", "mcpo / docker-compose.yml"),
        ("llm-optimierungen/spracheingabe-setup/docker-compose.yml", "whisper+piper / docker-compose.yml"),
        ("digital-twin-memory/docker-compose.standalone.yml", "digital-twin / docker-compose.yml"),
        ("agent-cli/configs/opencode.json", "agent-cli / opencode.json"),
        ("agent-cli/configs/goose-config.yaml", "agent-cli / goose-config.yaml"),
        ("image-video-setup/configs/comfyui.service", "comfyui / comfyui.service"),
    ]
    yaml_items = [{"path": p, "label": lbl} for p, lbl in yaml_candidates if is_safe_file(p)[0]]
    if yaml_items:
        groups.append({"title": "📄 Compose- & YAML-Dateien", "items": yaml_items})

    # 4. Ollama Modelfiles
    mf_dir = os.path.join(WORKSPACE, "llm-optimierungen/modelfiles")
    if os.path.isdir(mf_dir):
        mf_items = []
        for entry in sorted(os.listdir(mf_dir)):
            rel = f"llm-optimierungen/modelfiles/{entry}"
            if is_safe_file(rel)[0]:
                mf_items.append({"path": rel, "label": entry})
        if mf_items:
            groups.append({"title": "🦙 Ollama Modelfiles", "items": mf_items})

    return groups


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>__TITLE__ · KI-Cockpit Doku & YAML</title>
  <style>
    :root {
      --bg: #0f172a; --panel: #1e293b; --panel2: #162032; --border: #334155;
      --text: #e2e8f0; --muted: #94a3b8; --accent: #38bdf8; --code-bg: #0b1120;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg); color: var(--text); display: flex; height: 100vh; overflow: hidden;
    }
    aside {
      width: 330px; min-width: 270px; background: var(--panel2); border-right: 1px solid var(--border);
      display: flex; flex-direction: column; height: 100vh;
    }
    .brand {
      padding: 14px 16px; border-bottom: 1px solid var(--border); display: flex;
      flex-direction: column; gap: 10px;
    }
    .back-btn {
      display: inline-flex; align-items: center; gap: 6px; text-decoration: none;
      background: var(--panel); color: var(--accent); border: 1px solid var(--border);
      padding: 7px 11px; border-radius: 7px; font-size: 13px; font-weight: 600;
    }
    .back-btn:hover { border-color: var(--accent); }
    #filter {
      width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid var(--border);
      background: var(--bg); color: var(--text); font-size: 13px;
    }
    .nav-scroll { flex: 1; overflow-y: auto; padding: 10px 12px 24px; }
    .nav-group h4 {
      margin: 14px 4px 6px; font-size: 11.5px; text-transform: uppercase;
      letter-spacing: 0.05em; color: var(--muted);
    }
    .nav-item {
      display: block; padding: 6px 9px; margin: 2px 0; border-radius: 6px;
      color: var(--text); text-decoration: none; font-size: 13px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .nav-item:hover { background: var(--panel); color: var(--accent); }
    .nav-item.active { background: rgba(56, 189, 248, 0.16); color: var(--accent); font-weight: 600; }
    main { flex: 1; display: flex; flex-direction: column; height: 100vh; overflow: hidden; }
    header {
      padding: 12px 24px; background: var(--panel2); border-bottom: 1px solid var(--border);
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }
    .file-badge {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px;
      color: var(--muted); background: var(--bg); padding: 5px 10px; border-radius: 6px;
      border: 1px solid var(--border);
    }
    .copy-btn {
      cursor: pointer; background: var(--panel); color: var(--text); border: 1px solid var(--border);
      padding: 6px 12px; border-radius: 6px; font-size: 12.5px; font-weight: 600;
    }
    .copy-btn:hover { border-color: var(--accent); color: var(--accent); }
    .content-scroll { flex: 1; overflow-y: auto; padding: 26px 36px 60px; }
    .doc-box { max-width: 1040px; margin: 0 auto; line-height: 1.62; }
    .doc-box h1, .doc-box h2, .doc-box h3 { color: #f8fafc; border-bottom: 1px solid var(--border); padding-bottom: 6px; }
    .doc-box a { color: var(--accent); }
    .doc-box code {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.9em;
      background: var(--code-bg); padding: 2px 6px; border-radius: 4px;
    }
    .doc-box pre {
      background: var(--code-bg); border: 1px solid var(--border); border-radius: 8px;
      padding: 14px 16px; overflow-x: auto; line-height: 1.48;
    }
    .doc-box pre code { background: transparent; padding: 0; }
    .doc-box blockquote {
      margin: 14px 0; padding: 10px 16px; border-left: 4px solid var(--accent);
      background: rgba(30, 41, 59, 0.7); border-radius: 0 8px 8px 0;
    }
    .doc-box table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 14px; }
    .doc-box th, .doc-box td { border: 1px solid var(--border); padding: 8px 11px; text-align: left; }
    .doc-box th { background: var(--panel); }
    .doc-box tr:nth-child(even) { background: rgba(30, 41, 59, 0.4); }
    .mermaid { background: #0b1120; padding: 16px; border-radius: 8px; border: 1px solid var(--border); margin: 16px 0; text-align: center; }
    .yaml-line { display: flex; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; }
    .yaml-ln { width: 44px; color: #64748b; user-select: none; text-align: right; padding-right: 14px; flex-shrink: 0; }
    .yaml-code { white-space: pre; color: #e2e8f0; }
  </style>
</head>
<body>
  <aside>
    <div class="brand">
      <a class="back-btn" href="http://127.0.0.1:3001">⬅ Zurück zum KI-Cockpit (:3001)</a>
      <input id="filter" type="search" placeholder="🔍 Doku oder YAML filtern..." oninput="filterNav(this.value)"/>
    </div>
    <div class="nav-scroll" id="nav">__SIDEBAR_HTML__</div>
  </aside>
  <main>
    <header>
      <span class="file-badge">📂 __HOST_PATH__</span>
      <button class="copy-btn" onclick="copyRaw()">📋 Dateiinhalt kopieren</button>
    </header>
    <div class="content-scroll">
      <div class="doc-box" id="viewer">Lade Inhalt...</div>
    </div>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
  <script>
    const RAW_CONTENT = __RAW_JSON__;
    const IS_MARKDOWN = __IS_MD__;
    const CURRENT_DIR = __CUR_DIR_JSON__;

    function filterNav(q) {
      const term = q.toLowerCase();
      document.querySelectorAll('.nav-item').forEach(el => {
        el.style.display = el.textContent.toLowerCase().includes(term) ? 'block' : 'none';
      });
    }

    function copyRaw() {
      navigator.clipboard.writeText(RAW_CONTENT);
      const btn = document.querySelector('.copy-btn');
      btn.textContent = '✅ Kopiert!';
      setTimeout(() => btn.textContent = '📋 Dateiinhalt kopieren', 1500);
    }

    function escapeHtml(s) {
      return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }

    function renderCodeWithLines(text) {
      const lines = text.split('\\n');
      return '<pre><code>' + lines.map((l, idx) =>
        '<div class="yaml-line"><span class="yaml-ln">' + (idx + 1) + '</span><span class="yaml-code">' + escapeHtml(l) + '</span></div>'
      ).join('') + '</code></pre>';
    }

    function resolveRelativeLink(href) {
      if (!href || href.startsWith('http://') || href.startsWith('https://') || href.startsWith('#')) {
        return href;
      }
      if (href.startsWith('file:///home/clemi/Projekte/LLM/')) {
        const rel = href.replace('file:///home/clemi/Projekte/LLM/', '').split('#')[0];
        return '/view?file=' + encodeURIComponent(rel);
      }
      const clean = href.split('#')[0];
      const combined = (CURRENT_DIR ? CURRENT_DIR + '/' + clean : clean).split('/');
      const stack = [];
      for (const part of combined) {
        if (!part || part === '.') continue;
        if (part === '..') stack.pop();
        else stack.push(part);
      }
      return '/view?file=' + encodeURIComponent(stack.join('/'));
    }

    const viewer = document.getElementById('viewer');
    if (!IS_MARKDOWN) {
      viewer.innerHTML = renderCodeWithLines(RAW_CONTENT);
    } else if (window.marked) {
      const htmlOut = marked.parse(RAW_CONTENT);
      viewer.innerHTML = htmlOut;

      // Mermaid-Blöcke umwandeln
      viewer.querySelectorAll('pre code.language-mermaid').forEach(codeEl => {
        const div = document.createElement('div');
        div.className = 'mermaid';
        div.textContent = codeEl.textContent;
        codeEl.parentElement.replaceWith(div);
      });

      // Relative Links innerhalb des Workspaces klickbar machen
      viewer.querySelectorAll('a').forEach(a => {
        const rawHref = a.getAttribute('href');
        if (rawHref) a.setAttribute('href', resolveRelativeLink(rawHref));
      });

      if (window.mermaid) {
        mermaid.initialize({ startOnLoad: false, theme: 'dark' });
        mermaid.run({ querySelector: '.mermaid' });
      }
    } else {
      // Offline-Fallback falls kein CDN erreichbar ist
      viewer.innerHTML = renderCodeWithLines(RAW_CONTENT);
    }
  </script>
</body>
</html>
"""


class DocsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
            return

        params = urllib.parse.parse_qs(parsed.query)
        rel_file = params.get("file", ["docs/README.md"])[0].lstrip("/")

        ok, real_target = is_safe_file(rel_file)
        if not ok:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"Datei nicht gefunden oder gesperrt: {rel_file}".encode("utf-8"))
            return

        try:
            with open(real_target, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as exc:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(str(exc).encode("utf-8"))
            return

        catalog = build_sidebar_catalog()
        sb_parts = []
        for grp in catalog:
            sb_parts.append(f'<div class="nav-group"><h4>{html.escape(grp["title"])}</h4>')
            for item in grp["items"]:
                active = " active" if item["path"] == rel_file else ""
                url = "/view?file=" + urllib.parse.quote(item["path"])
                sb_parts.append(f'<a class="nav-item{active}" href="{url}" title="{html.escape(item["path"])}">{html.escape(item["label"])}</a>')
            sb_parts.append("</div>")

        is_md = rel_file.lower().endswith(".md")
        cur_dir = posixpath.dirname(rel_file)
        page = (
            HTML_TEMPLATE
            .replace("__TITLE__", html.escape(os.path.basename(rel_file)))
            .replace("__SIDEBAR_HTML__", "".join(sb_parts))
            .replace("__HOST_PATH__", html.escape(f"{HOST_PREFIX}/{rel_file}"))
            .replace("__RAW_JSON__", json.dumps(content))
            .replace("__IS_MD__", "true" if is_md else "false")
            .replace("__CUR_DIR_JSON__", json.dumps(cur_dir))
        )

        payload = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 3002), DocsHandler)
    server.serve_forever()
