"""Bileşim kökü: merkezi kenardaki bağdaştırıcılarla birleştirir ve `app`'i üretir.

Çalıştırma:
    python -m uvicorn fistik.uygulama:app --app-dir src --port 8000

Ortam değişkenleri:
    FISTIK_DB         SQLite dosya yolu (varsayılan: proje kökünde fistik.db)
    FISTIK_TEST_MODU  "1" ise test kancaları (/_test/sifirla, /_test/saat) açık ve
                      saat ayarlanabilir; değilse kancalar yoktur (404).
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI

from fistik.kenar.api import uygulama_olustur
from fistik.kenar.saat import AyarlanabilirSaat, SistemSaati
from fistik.kenar.sqlite_depo import SqliteDepo
from fistik.merkez.kullanim import FistikSistemi

PROJE_KOKU = Path(__file__).resolve().parents[2]


def olustur(db_yolu: str | None = None, test_modu: bool | None = None) -> FastAPI:
    if db_yolu is None:
        db_yolu = os.environ.get("FISTIK_DB") or str(PROJE_KOKU / "fistik.db")
    if test_modu is None:
        test_modu = os.environ.get("FISTIK_TEST_MODU") == "1"
    depo = SqliteDepo(db_yolu)
    if test_modu:
        saat = AyarlanabilirSaat()
        return uygulama_olustur(FistikSistemi(depo, saat), test_saati=saat)
    return uygulama_olustur(FistikSistemi(depo, SistemSaati()))


app = olustur()
