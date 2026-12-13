"""Birim testleri (beyaz kutu): src/ yolunu ekler ve ortak fikstürleri sağlar.

Çalıştırma (proje kökünden):  python -m pytest tests/birim -q
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from fistik.kenar.saat import AyarlanabilirSaat  # noqa: E402
from fistik.kenar.sqlite_depo import SqliteDepo  # noqa: E402
from fistik.merkez import takvim  # noqa: E402
from fistik.merkez.kullanim import FistikSistemi  # noqa: E402


def an(ss_dd_sn: str, gun: str = "2026-09-15") -> datetime:
    return datetime.fromisoformat(f"{gun}T{ss_dd_sn}+03:00")


@pytest.fixture
def saat():
    s = AyarlanabilirSaat()
    s.ayarla(an("08:00:00"))
    return s


@pytest.fixture
def depo(tmp_path):
    return SqliteDepo(str(tmp_path / "birim.db"))


@pytest.fixture
def sistem(depo, saat):
    return FistikSistemi(depo, saat)


ORNEK = {"BIRINCI": "400.00", "IKINCI": "350.00", "UCUNCU": "300.00"}
_ = takvim
