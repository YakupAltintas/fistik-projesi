"""Kabul paketini YALITILMIŞ bir sunucuya karşı koşar.

Her koşu kendi boş portunda, kendi geçici veritabanıyla yeni bir sunucu açar ve
iş bitince kapatır. Böylece iki koşu birbirinin verisini silemez
(docs/16-gelistirme-gunlugu.md, bulgu B-G7). Hafta 12'deki CI hattı da bunu kullanacak.

Kullanım:  python scripts/kabul_kos.py [pytest seçenekleri]
Örnek:     python scripts/kabul_kos.py -q tests/kabul/test_odeme.py
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bos_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    port = bos_port()
    url = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="fistik_kabul_") as gecici:
        ortam = dict(os.environ, FISTIK_TEST_MODU="1", FISTIK_DB=os.path.join(gecici, "kabul.db"))
        sunucu = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "fistik.uygulama:app", "--app-dir",
             os.path.join(KOK, "src"), "--port", str(port), "--log-level", "warning"],
            env=ortam, cwd=KOK)
        try:
            for _ in range(60):
                try:
                    urllib.request.urlopen(url + "/stok", timeout=1)
                    break
                except OSError:
                    if sunucu.poll() is not None:
                        print("Sunucu başlamadı.", file=sys.stderr)
                        return 2
                    time.sleep(0.5)
            else:
                print("Sunucu 30 sn içinde cevap vermedi.", file=sys.stderr)
                return 2
            return subprocess.call([sys.executable, "-m", "pytest", "-p", "no:cacheprovider",
                                    *sys.argv[1:]],
                                   cwd=KOK, env=dict(os.environ, FISTIK_SUT_URL=url,
                                            FISTIK_KANCALAR_ZORUNLU="1"))
        finally:
            sunucu.terminate()
            try:
                sunucu.wait(timeout=10)
            except subprocess.TimeoutExpired:
                sunucu.kill()


if __name__ == "__main__":
    sys.exit(main())
