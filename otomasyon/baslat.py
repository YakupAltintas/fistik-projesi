"""Fıstık Alım Otomasyonu'nu başlatır.

Çalıştırma (proje kökünden):
    .venv\\Scripts\\python.exe otomasyon\\baslat.py

Tarayıcıda http://localhost:8000/ açılır. İlk açılışta yönetici hesabı oluşturulur.
"""
from __future__ import annotations

import os
import sys
import threading
import webbrowser
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KOK / "src"), str(KOK)]

from otomasyon.sunucu import olustur  # noqa: E402

ORNEK = "--ornek" in sys.argv
if ORNEK:
    # Tanıtım modu: 30 günlük örnek veriyle ayrı veritabanları; gerçek veriye dokunmaz.
    from otomasyon.ornek_veri import ORNEK_DB, ORNEK_KULLANICI_DB, olustur as ornek_olustur
    if not ORNEK_DB.exists() or "--yenile" in sys.argv:
        ornek_olustur()
    app = olustur(str(ORNEK_DB), str(ORNEK_KULLANICI_DB))
else:
    app = olustur()

if __name__ == "__main__":
    import uvicorn

    port = int(next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--port=")), os.environ.get("FISTIK_PORT", "8000")))
    if "--tarayicisiz" not in sys.argv:
        threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{port}/")).start()
    print(("TANITIM MODU (örnek veri) · " if ORNEK else "") + f"Fıstık Alım Otomasyonu çalışıyor: http://localhost:{port}/   (kapatmak için Ctrl+C)")
    # Erişim kaydı kapalı: arama sorgularındaki TC gibi kişisel veriler kayda düşmez (KVKK).
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning", access_log=False)
