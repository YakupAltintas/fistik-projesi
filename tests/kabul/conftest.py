"""Ortak fikstürler.

Çalışan bir sistem yoksa (FISTIK_SUT_URL tanımlı değilse) bütün kabul testleri
atlanır. Hoca: "Testlerin henüz çalışan bir sisteme karşı çalıştırılması
gerekmez" (H9-S26 NOT).

Çalıştırmak için:
    set FISTIK_SUT_URL=http://127.0.0.1:8000      (PowerShell: $env:FISTIK_SUT_URL="...")
    pytest tests/kabul
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import pytest

from surucu import HttpSurucu

# Örnek fiyatlar (06-kabul-kriterleri.md başlığı): 400 / 350 / 300 TL/kg
ORNEK_FIYATLAR = {"BIRINCI": "400.00", "IKINCI": "350.00", "UCUNCU": "300.00"}

# Bütün testlerde kullanılan sabit gün (V-04: Türkiye saati)
GUN = "2026-09-15"

# Kancaların VARLIĞINI bildiğimiz koşularda (kendi sunucumuz: scripts/kabul_kos.py,
# kapsam.py, mutasyon.py) kanca çalışmazsa test ATLANMAZ, HATA verir. Aksi hâlde
# bozulan bir saat kancası 9 testi sessizce atlatır (Hafta 11 mutantları #61, #62).
KANCALAR_ZORUNLU = os.environ.get("FISTIK_KANCALAR_ZORUNLU") == "1"


def _kanca_yok(mesaj: str) -> None:
    if KANCALAR_ZORUNLU:
        pytest.fail(f"{mesaj} — ama FISTIK_KANCALAR_ZORUNLU=1")
    pytest.skip(mesaj)


def saat(ss_dd_sn: str) -> str:
    """'14:00:00' -> '2026-09-15T14:00:00+03:00'"""
    return f"{GUN}T{ss_dd_sn}+03:00"


@pytest.fixture
def sistem():
    url = os.environ.get("FISTIK_SUT_URL")
    if not url:
        pytest.skip("Çalışan sistem yok: FISTIK_SUT_URL tanımlı değil")
    s = HttpSurucu(url)
    if not s.sifirla():
        _kanca_yok("Sözleşmede sıfırlama kancası yok (13-dogrulama-paketi §1)")
    # Fiyat ve teslimat aynı günde olmalı. Saat kancası varsa sabit gün (GUN),
    # yoksa sunucunun bugünü kullanılır (Türkiye saati, V-04).
    if s.saat_ayarla(saat("08:00:00")):
        s.gun = GUN
        s.saat_kontrolu = True
    elif KANCALAR_ZORUNLU:
        pytest.fail("Saat kancası çalışmadı — ama FISTIK_KANCALAR_ZORUNLU=1")
    else:
        s.gun = datetime.now(timezone(timedelta(hours=3))).date().isoformat()
        s.saat_kontrolu = False
    yield s


@pytest.fixture
def saatli_sistem(sistem):
    """Saat kontrolü gerektiren testler (AC-08 … AC-11) için."""
    if not sistem.saat_kontrolu:
        pytest.skip("Sözleşmede saat kancası yok (12-c4-ve-arayuz §4 madde 1)")
    return sistem
