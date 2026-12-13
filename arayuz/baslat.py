"""Kantar paneli: ürünün API'sini değiştirmeden üstüne bir web arayüzü ekleyip başlatır.

Çalıştırma (proje kökünden):
    .venv\\Scripts\\python.exe arayuz\\baslat.py

Sonra tarayıcıda: http://localhost:8000/

Arayüz yalnızca kenardaki bir sunum katmanıdır: hiçbir iş kuralı içermez, her işlemi
var olan HTTP API'sine gönderir ve sistemin cevabını (hata kodları dahil) gösterir.
src/ altındaki ürün koduna ve testlere dokunmaz; `app` nesnesine yalnızca statik dosya
yolu eklenir.
"""
from __future__ import annotations

import os
import sys
import threading
import webbrowser
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from fastapi.responses import RedirectResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from fistik.uygulama import app  # noqa: E402

app.mount("/panel", StaticFiles(directory=Path(__file__).parent / "statik", html=True), name="panel")


@app.get("/", include_in_schema=False)
async def ana_sayfa():
    return RedirectResponse("/panel/")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("FISTIK_PORT", "8000"))
    if "--tarayicisiz" not in sys.argv:
        threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{port}/")).start()
    print(f"Kantar paneli: http://localhost:{port}/   (durdurmak için Ctrl+C)")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
