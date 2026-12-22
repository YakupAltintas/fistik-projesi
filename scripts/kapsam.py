"""Kara kutu kabul paketinin ürün kodunda ne kadar yer gezdiğini ölçer (H11: kapsam).

Kapsam, testlerin hangi satırları / dalları ÇALIŞTIRDIĞINI söyler; sonucun kontrol
edilip edilmediğini söylemez. Düşük kapsam kesin bir sorundur; yüksek kapsam tek başına
bir şey kanıtlamaz. Bu yüzden mutasyon skoruyla (scripts/mutasyon.py) birlikte okunur.

Ölçücü sunucuyla aynı süreçte olmalıdır. Bu betik:
  1. coverage'ı başlatır,
  2. sunucuyu (test modunda, geçici veritabanıyla) bir iş parçacığında açar,
  3. kabul paketini aynı süreçte pytest ile koşar,
  4. sunucuyu durdurup dosya bazında satır ve dal kapsamını yazar.

Kullanım:  python scripts/kapsam.py [--html klasör]
"""
from __future__ import annotations

import argparse
import os
import socket
import sys
import tempfile
import threading
import time
import urllib.request

import coverage

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", help="HTML rapor klasörü")
    a = ap.parse_args()

    gecici = tempfile.mkdtemp(prefix="fistik_kapsam_")
    os.environ["FISTIK_TEST_MODU"] = "1"
    os.environ["FISTIK_KANCALAR_ZORUNLU"] = "1"
    os.environ["FISTIK_DB"] = os.path.join(gecici, "kapsam.db")

    cov = coverage.Coverage(source=[os.path.join(KOK, "src", "fistik")], branch=True,
                            data_file=os.path.join(gecici, ".coverage"))
    cov.start()

    sys.path.insert(0, os.path.join(KOK, "src"))
    import uvicorn  # noqa: E402
    from fistik.uygulama import app  # noqa: E402

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    sunucu = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    is_parcacigi = threading.Thread(target=sunucu.run, daemon=True)
    is_parcacigi.start()
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/stok", timeout=1)
            break
        except OSError:
            time.sleep(0.5)

    import pytest  # noqa: E402
    os.environ["FISTIK_SUT_URL"] = f"http://127.0.0.1:{port}"
    os.chdir(KOK)
    kod = pytest.main(["tests/kabul", "-q", "-p", "no:cacheprovider"])

    sunucu.should_exit = True
    is_parcacigi.join(timeout=10)
    cov.stop()
    cov.save()
    print()
    toplam = cov.report(show_missing=False, skip_empty=True)
    if a.html:
        cov.html_report(directory=a.html)
    print(f"\nToplam kapsam (satır + dal): %{toplam:.1f} · pytest çıkış kodu: {int(kod)}")
    return int(kod)


if __name__ == "__main__":
    sys.exit(main())
