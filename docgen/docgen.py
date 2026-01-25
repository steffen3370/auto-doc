import json
import os
import time
from pathlib import Path

import requests

OPENAPI_URL = os.environ.get("OPENAPI_URL", "")
CHATS_DIR = Path(os.environ.get("CHATS_DIR", "/knowledge/chats"))
OUT_DIR = Path(os.environ.get("OUT_DIR", "/generated"))

def safe_write(path: Path, data: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    tmp.replace(path)

def main() -> None:
    if not OPENAPI_URL:
        raise SystemExit("OPENAPI_URL ist leer. Bitte in .env setzen.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1) OpenAPI holen (Single Source of Truth: laufende FastAPI)
    r = requests.get(OPENAPI_URL, timeout=25)
    r.raise_for_status()
    openapi = r.json()

    safe_write(OUT_DIR / "openapi_base.json", json.dumps(openapi, indent=2, ensure_ascii=False))

    # 2) API Inventar (sofort sichtbarer Quick-Check)
    paths = openapi.get("paths", {})
    lines = [
        "# API Inventory",
        "",
        f"- Source: `{OPENAPI_URL}`",
        f"- Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]
    for path, methods in sorted(paths.items()):
        for m, spec in sorted(methods.items()):
            if m.startswith("x-"):
                continue
            summary = (spec.get("summary") or "").strip()
            opid = (spec.get("operationId") or "").strip()
            tags = spec.get("tags") or ["misc"]
            tag = tags[0] if tags else "misc"
            lines.append(f"- **{m.upper()}** `{path}` _(tag: {tag})_ — {summary} `opId={opid}`")
    safe_write(OUT_DIR / "api_inventory.md", "\n".join(lines) + "\n")

    # 3) Simple Startseite
    chat_count = 0
    if CHATS_DIR.exists():
        chat_count = len([p for p in CHATS_DIR.rglob('*') if p.is_file()])

    html = f"""<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\"/>
  <title>LBS Docs</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; }}
    code {{ background:#f3f3f3; padding:2px 4px; border-radius:4px; }}
    a {{ text-decoration:none; }}
  </style>
</head>
<body>
  <h1>LBS Docs</h1>
  <p>OpenAPI wurde aus <code>{OPENAPI_URL}</code> gezogen.</p>
  <ul>
    <li><a href=\"./openapi_base.json\">openapi_base.json</a></li>
    <li><a href=\"./api_inventory.md\">api_inventory.md</a></li>
  </ul>
  <p>Chat-Files im Knowledge-Ordner: <b>{chat_count}</b></p>
  <p><small>Next step: aus Chats Swagger-Overlay + Doku rendern (kommt als nächster Ausbauschritt).</small></p>
</body>
</html>
"""
    safe_write(OUT_DIR / "index.html", html)

    print("OK: generated openapi_base.json, api_inventory.md, index.html")

if __name__ == "__main__":
    main()
