"""
title: W7800 VRAM komplett freigeben (Alle Engines)
author: clemi-pc
version: 1.0.0
description: Entlädt per 1-Klick direkt aus Open WebUI heraus alle inaktiven Modelle in Ollama, Strata, llama-speedup und ComfyUI über den lokalen vram-arbiter.
"""

import json
import urllib.request


class Action:
    async def action(
        self,
        body: dict,
        __user__=None,
        __event_emitter__=None,
        __event_call__=None,
    ):
        if __event_emitter__:
            await __event_emitter__(
                {
                    "type": "status",
                    "data": {"description": "🧹 Räume W7800 VRAM über alle Engines frei...", "done": False},
                }
            )
        try:
            req = urllib.request.Request("http://vram-arbiter:3003/api/free-all", method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                json.loads(resp.read().decode("utf-8"))
            msg = "✅ W7800 VRAM bereinigt (Ollama, Strata, llama-speedup & ComfyUI-Cache entladen)."
        except Exception as exc:
            msg = f"⚠️ VRAM-Arbiter Fehler: {exc}"

        if __event_emitter__:
            await __event_emitter__(
                {"type": "status", "data": {"description": msg, "done": True}}
            )
