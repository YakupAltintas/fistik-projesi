"""Sınır kuralları (ADR-001, 11 §2): merkez dış dünyayı import etmez; yasak modül adı yok."""
import ast
import pathlib

import fistik

KOK = pathlib.Path(fistik.__file__).parent
YASAK_IMPORT = {"fastapi", "pydantic", "starlette", "uvicorn", "sqlite3", "time", "httpx", "fistik.kenar"}
YASAK_AD = {"utils", "yardimci", "ortak"}


def _importlar(dosya):
    agac = ast.parse(dosya.read_text(encoding="utf-8"))
    for dugum in ast.walk(agac):
        if isinstance(dugum, ast.Import):
            for a in dugum.names:
                yield a.name
        elif isinstance(dugum, ast.ImportFrom) and dugum.module and dugum.level == 0:
            yield dugum.module


def test_merkez_dis_dunyayi_import_etmez():
    for dosya in (KOK / "merkez").glob("*.py"):
        for ad in _importlar(dosya):
            assert not any(ad == y or ad.startswith(y + ".") for y in YASAK_IMPORT), (dosya.name, ad)


def test_merkez_saati_kendisi_okumaz():
    for dosya in (KOK / "merkez").glob("*.py"):
        metin = dosya.read_text(encoding="utf-8")
        assert ".now(" not in metin and ".today(" not in metin and "utcnow" not in metin, dosya.name


def test_yasak_modul_adi_yok():
    for dosya in KOK.rglob("*.py"):
        assert dosya.stem not in YASAK_AD, dosya
