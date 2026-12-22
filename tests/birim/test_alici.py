"""M-14 Alıcı Kaydı: beklenen değerler docs/06 AC-32, AC-33, docs/09 S-09 ve INV-13'ten gelir."""
from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from conftest import ORNEK
from fistik.kenar.sqlite_depo import SqliteDepo
from fistik.merkez.hatalar import IsHatasi
from fistik.merkez.kalite import KaliteSinifi as K
from fistik.merkez.kullanim import FistikSistemi

TC = "10000000146"


def _kod(islem, *a) -> str:
    with pytest.raises(IsHatasi) as h:
        islem(*a)
    return h.value.kod


def _adlar(s):
    return [o.alici.ad for o in s.alici_ozetleri()]


def test_alici_bir_kez_kaydedilir_ve_listede_gorunur(sistem):  # S-09
    a = sistem.alici_kaydet("  Güneş   Kuruyemiş ", " 0532 111 22 33 ")
    b = sistem.alici_kaydet("Ova Gıda", "")
    assert (a.ad, a.telefon, b.telefon) == ("Güneş Kuruyemiş", "0532 111 22 33", "")
    assert sistem.alici_kaydet("Dağ Gıda", None).telefon == ""
    assert _adlar(sistem) == ["Güneş Kuruyemiş", "Ova Gıda", "Dağ Gıda"]


@pytest.mark.parametrize("ad", ["", "   ", None])
def test_ad_zorunlu(sistem, ad):
    assert _kod(sistem.alici_kaydet, ad, "0532") == "ZORUNLU_ALAN_EKSIK"
    assert _adlar(sistem) == []


@pytest.mark.parametrize("kayitli, girilen", [
    ("Güneş Kuruyemiş", "GÜNEŞ KURUYEMİŞ"), ("Güneş Kuruyemiş", "güneş  kuruyemiş"),  # AC-33
    ("Işık Gıda", "IŞIK GIDA"), ("İnci", "inci"),  # Türkçe ı/I ve i/İ
])
def test_ayni_ad_ikinci_kez_kaydedilemez(sistem, kayitli, girilen):
    sistem.alici_kaydet(kayitli, "")
    assert _kod(sistem.alici_kaydet, girilen, "0532") == "ALICI_ZATEN_KAYITLI"
    assert _adlar(sistem) == [kayitli]


def test_farkli_ad_kabul_edilir(sistem):  # AC-33, son satır
    sistem.alici_kaydet("Güneş Kuruyemiş", "")
    sistem.alici_kaydet("Güneş Gıda", "")
    assert len(_adlar(sistem)) == 2


def test_eszamanli_ayni_kayittan_biri_kabul_edilir(sistem):  # INV-13
    def kaydet(_):
        try:
            sistem.alici_kaydet("Güneş", "")
            return "TAMAM"
        except IsHatasi as h:
            return h.kod
    with ThreadPoolExecutor(2) as havuz:
        assert sorted(havuz.map(kaydet, range(2))) == ["ALICI_ZATEN_KAYITLI", "TAMAM"]


def test_alicinin_toplamlari_ve_satislari(sistem):  # AC-32
    sistem.fiyat_gir("2026-09-15", ORNEK)
    sistem.uretici_kaydet(TC, "Ali Kara", "05321234567")
    sistem.sinif_ver(sistem.teslimat_tart(TC, "100.0", "0.0").no, "BIRINCI")
    gunes, ova = sistem.alici_kaydet("Güneş Kuruyemiş", ""), sistem.alici_kaydet("Ova Gıda", "")
    s1 = sistem.satis_yap(gunes.no, "BIRINCI", "40.0", "500.00", "k1")
    s2 = sistem.satis_yap(gunes.no, "BIRINCI", "10.0", "500.00", "k2")
    ilk, ikinci = (o.satis for o in sistem.alici_ozetleri())
    assert (ilk.adet, ilk.kg, ilk.tutar) == (2, Decimal("50.0"), Decimal("25000.00"))
    assert (ikinci.adet, ikinci.kg, ikinci.tutar) == (0, Decimal("0"), Decimal("0"))
    d = sistem.alici_dokumu(gunes.no)
    assert (d.alici, d.satislar, d.satis) == (gunes, [s1, s2], ilk)
    assert sistem.alici_dokumu(ova.no).satislar == []


def test_kayitli_olmayan_alici_bulunamaz(sistem):
    assert _kod(sistem.alici_dokumu, 99) == "ALICI_BULUNAMADI"
    assert _kod(sistem.alici_dokumu, None) == "ALICI_BULUNAMADI"


def test_eski_bicimdeki_satislar_alici_kaydina_baglanir(tmp_path, saat):
    """İlk sürüm alıcıyı satışta metin olarak tutuyordu; açılışta kayıp olmadan dönüştürülür (ADR-009)."""
    yol = str(tmp_path / "eski.db")
    c = sqlite3.connect(yol)
    c.execute("CREATE TABLE satis (id INTEGER PRIMARY KEY, alici TEXT NOT NULL, sinif TEXT NOT NULL, kg TEXT NOT NULL, "
              "birim_fiyat TEXT NOT NULL, tutar TEXT NOT NULL, istek_kimligi TEXT NOT NULL UNIQUE, zaman TEXT NOT NULL)")
    z = "2026-12-22T11:00:00.000000+00:00"
    c.executemany("INSERT INTO satis VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [
        (1, "Güneş Kuruyemiş", "BIRINCI", "40.0", "500.00", "20000.00", "k1", z),
        (2, "Ova Gıda", "IKINCI", "5.0", "400.00", "2000.00", "k2", z),
        (5, "güneş  kuruyemiş", "BIRINCI", "10.0", "500.00", "5000.00", "k3", z)])
    c.commit()
    c.close()
    for _ in range(2):  # ikinci açılış hiçbir şeyi değiştirmez
        s = FistikSistemi(SqliteDepo(yol), saat)
        assert [(o.alici.ad, o.satis.adet, o.satis.tutar) for o in s.alici_ozetleri()] == [
            ("Güneş Kuruyemiş", 2, Decimal("25000.00")), ("Ova Gıda", 1, Decimal("2000.00"))]
        assert [(x.no, x.sinif, x.kg, x.istek_kimligi) for x in s.satis_listesi(None, None)] == [
            (1, K.BIRINCI, Decimal("40.0"), "k1"), (2, K.IKINCI, Decimal("5.0"), "k2"), (5, K.BIRINCI, Decimal("10.0"), "k3")]


def test_sifirla_alicilari_da_siler(sistem):
    sistem.alici_kaydet("Güneş", "")
    sistem.sifirla()
    assert _adlar(sistem) == []
