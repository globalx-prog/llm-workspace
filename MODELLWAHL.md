# Modellwahl — Benötigte lokale Modelle (Stand: 06.12.2026)

*Hardware: AMD Radeon Pro W7800 (48 GB VRAM) — ausschließlich **bereits lokal installierte** Modelle (keine weiteren Downloads nötig). Alle Werte live im Groß-Kontext-Benchmark (~13k Code-Prefill) gemessen.*

| Modell (Kontext · VRAM · Speed @ Groß-Kontext) | Architektur / Plan | Coding / Build / Chat | Speed / Parallel (ComfyUI) | Extrem-Kontext (256k–1M) | Vision / OCR | RAG / Suche | Security (Unzensiert) | Bild / Audio (Lokal) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`qwen4-35b-a3b`** *(Strata `Balanced` + MTP, `128k`, 27,4 GB, **91,90 t/s**)* | ✅ | **👑 Speed-Leistungs-König** | ✅ *(schnellstes Modell)* | **⭐ Beste Wahl** *(Ollama 1M)* | ✅ *(Ollama)* | — | — | — |
| **`Qwen3.8-Flash-Next`** *(Strata, `128k`, 44,2 GB, **57,00 t/s**)* | **👑 Hard-Mode-König** | ✅ *(Komplexe Logik)* | — | — | — | — | — | — |
| **`inkling-2-mini`** *(Strata `SQ-20`, `128k`, 22,2 GB, **44,50 t/s**)* | ✅ *(Repo-Fixes)* | ✅ *(Looped)* | — | — | — | — | — | — |
| **`qwen3-coder-speed`** *(Ollama, `64k`, 23,6 GB, **65,92 t/s**)* | — | ✅ *(Backup)* | **⭐ Ollama-Speed-Backup** | — | — | — | — | — |
| **`qwen2.5vl:7b`** *(Ollama, `32k`, 9,8 GB, **61,69 t/s**)* | — | — | ✅ *(Ultra-leicht)* | — | **⭐ Beste Wahl** | — | — | — |
| **`bge-m3`** *(Ollama, `8k`, ~1,2 GB)* | — | — | — | — | — | **⭐ Beste Wahl** | — | — |
| **`llama3.3-70b-abliterated-speculative`** *(Port 5002, `32k`, 42,5 GB, **14,28 t/s**)* | — | — | — | — | — | — | **⭐ Beste Wahl** | — |
| **`Juggernaut XL` / `Whisper`** *(ComfyUI / `spracheingabe-setup`)* | — | — | — | — | — | — | — | **⭐ Bild / STT** |

### Hinweis
* **`qwen4-35b-a3b` in Strata (`91,90 t/s`)** schlägt sogar `qwen3-coder-speed` (`65,92 t/s`) und ist **+83 % schneller** als Ollama `qwen4:35b-a3b` (`50,31 t/s`) – *historischer Messstand; das Ollama-Duplikat `qwen4:35b-a3b` ist seit der Umstellung auf Strata nicht mehr installiert, qwen4 läuft nur noch als `strata/qwen4-35b-a3b`*.
* **`qwen3_coder14b_16K:latest`** (`26,16 t/s`) und **`llama3.3-70b-abliterated-speed:latest`** (`8,65 t/s`) können bei Bedarf gelöscht werden (`ollama rm ...`).
