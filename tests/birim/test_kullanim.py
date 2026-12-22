"""Kullanım durumları: gerçek SQLite deposu + ayarlanabilir saatle (beyaz kutu)."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from conftest import ORNEK, an
from fistik.merkez import hatalar
from fistik.merkez.hatalar import IsHatasi
from fistik.merkez.kalite import KaliteSinifi as K
from fistik.merkez.teslimat import TeslimatDurumu as D

TC = "12345678901"


def _hata(fn, *a):
    with pytest.raises(IsHatasi) as e:
        fn(*a)
    return e.value.kod


def test_uretici_kaydi_ve_tc_kurallari(sistem):
    u = sistem.uretici_kaydet(TC, "Ahmet", "0532")
    assert sistem.uretici_sorgula(TC)[0].no == u.no
    assert _hata(sistem.uretici_kaydet, TC, "Mehmet", "0533") == hatalar.URETICI_ZATEN_KAYITLI
    assert _hata(sistem.uretici_kaydet, "１２３４５６７８９０１", "A", "1") == hatalar.GECERSIZ_TC  # tam genişlik rakam
    assert _hata(sistem.uretici_kaydet, "22222222222", " ", "1") == hatalar.ZORUNLU_ALAN_EKSIK


def test_fiyat_tartimda_dondurulur_ve_sinir_ani(sistem, saat):
    sistem.uretici_kaydet(TC, "A", "1")
    saat.ayarla(an("09:00:00"))
    sistem.fiyat_gir("2026-09-15", ORNEK)
    saat.ayarla(an("13:59:59"))
    once = sistem.teslimat_tart(TC, "500.0", "0.0")
    saat.ayarla(an("14:00:00"))
    sistem.fiyat_gir("2026-09-15", {**ORNEK, "BIRINCI": "420.00"})
    sinirda = sistem.teslimat_tart(TC, "500.0", "0.0")  # VARSAYIM: değişim saniyesinde yeni fiyat
    assert once.birim_fiyatlar[K.BIRINCI] == Decimal("400.00")
    assert sinirda.birim_fiyatlar[K.BIRINCI] == Decimal("420.00")
    t = sistem.sinif_ver(once.no, "BIRINCI")
    assert t.deger == Decimal("200000.00")


def test_fiyatsiz_teslimat_gunun_ilk_fiyatini_alir_ret_almaz(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    tartildi = sistem.teslimat_tart(TC, "500.0", "0.0")
    sinifli = sistem.teslimat_tart(TC, "10.1", "0.0")
    ret = sistem.teslimat_tart(TC, "5.0", "0.0")
    sistem.sinif_ver(sinifli.no, "UCUNCU")
    sistem.sinif_ver(ret.no, "RET")
    sistem.fiyat_gir("2026-09-15", {**ORNEK, "UCUNCU": "300.45"})
    sistem.fiyat_gir("2026-09-15", {**ORNEK, "UCUNCU": "999.99"})  # ikinci sürüm bağlanmış fiyatı değiştirmez
    assert sistem.teslimat_sorgula(tartildi.no)[0].birim_fiyatlar[K.UCUNCU] == Decimal("300.45")
    assert sistem.teslimat_sorgula(sinifli.no)[0].deger == Decimal("3034.55")
    r = sistem.teslimat_sorgula(ret.no)[0]
    assert r.birim_fiyatlar is None and r.deger == Decimal("0") and r.durum == D.REDDEDILDI


def test_stok_siniflandirmada_girer_duzeltmede_guncellenir(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    sistem.fiyat_gir("2026-09-15", ORNEK)
    t = sistem.teslimat_tart(TC, "500.0", "0.0")
    assert sistem.stok()[K.BIRINCI] == 0
    sistem.sinif_ver(t.no, "BIRINCI")
    sistem.tartim_duzelt(t.no, "470.0", "20.0", "kantar", "ayse")
    assert sistem.stok()[K.BIRINCI] == Decimal("450.0")
    t2, gecmis = sistem.teslimat_sorgula(t.no)
    assert t2.deger == Decimal("180000.00")
    assert (gecmis[0].eski_net_kg, gecmis[0].yeni_net_kg, gecmis[0].kullanici) == (Decimal("500.0"), Decimal("450.0"), "ayse")


def test_red_hicbir_seyi_degistirmez(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    sistem.fiyat_gir("2026-09-15", ORNEK)
    t = sistem.teslimat_tart(TC, "500.0", "0.0")
    sistem.sinif_ver(t.no, "RET")
    once = sistem.teslimat_sorgula(t.no)
    assert _hata(sistem.tartim_duzelt, t.no, "470.0", "20.0", "x") == hatalar.GECERSIZ_DURUM
    assert _hata(sistem.tartim_duzelt, t.no, "470.0", "20.0", "") == hatalar.ZORUNLU_ALAN_EKSIK
    assert sistem.teslimat_sorgula(t.no) == once


def test_avans_siniri_tekrar_istek_ve_fifo_mahsup(sistem):
    u = sistem.uretici_kaydet(TC, "A", "1")
    assert sistem.avans_ver(u.no, "40000.00", "a") == Decimal("40000.00")
    assert sistem.avans_ver(u.no, "40000.00", "a") == Decimal("40000.00")  # aynı kimlik: ilk cevap
    assert _hata(sistem.avans_ver, u.no, "10000.01", "b") == hatalar.AVANS_SINIRI_ASILDI
    assert _hata(sistem.avans_ver, u.no, "0.001", "c") == hatalar.GECERSIZ_TUTAR
    assert sistem.avans_ver(u.no, "10000.00", "d") == Decimal("50000.00")
    sistem.fiyat_gir("2026-09-15", ORNEK)
    t = sistem.teslimat_tart(TC, "12.5", "0.0")
    sistem.sinif_ver(t.no, "BIRINCI")
    o = sistem.odeme_yap(t.no, "o1")
    assert (o.deger, o.kesinti, o.hak_edis, o.dusulen_avans, o.odenecek) == (
        Decimal("5000.00"), Decimal("100.00"), Decimal("4900.00"), Decimal("4900.00"), Decimal("0.00"))
    assert sistem.uretici_sorgula(TC)[1] == Decimal("45100.00")
    assert sistem.odeme_yap(t.no, "o1") == o  # aynı kimlik: ilk cevap
    assert _hata(sistem.odeme_yap, t.no, "o2") == hatalar.ZATEN_ODENDI


def test_degersiz_siniflandirilmis_odenemez(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    t = sistem.teslimat_tart(TC, "500.0", "0.0")
    assert _hata(sistem.odeme_yap, t.no, "x") == hatalar.GECERSIZ_DURUM
    sistem.sinif_ver(t.no, "BIRINCI")
    assert _hata(sistem.odeme_yap, t.no, "x") == hatalar.DEGER_HESAPLANMADI


def test_eszamanli_odemeden_yalnizca_biri(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    sistem.fiyat_gir("2026-09-15", ORNEK)
    t = sistem.teslimat_tart(TC, "500.0", "0.0")
    sistem.sinif_ver(t.no, "BIRINCI")

    def ode(i):
        try:
            sistem.odeme_yap(t.no, f"k{i}")
            return "OK"
        except IsHatasi as e:
            return e.kod

    with ThreadPoolExecutor(8) as h:
        sonuc = list(h.map(ode, range(8)))
    assert sonuc.count("OK") == 1 and sonuc.count(hatalar.ZATEN_ODENDI) == 7
    assert len(sistem.odemeler(t.no)) == 1


def test_sifirla(sistem):
    sistem.uretici_kaydet(TC, "A", "1")
    sistem.sifirla()
    assert _hata(sistem.uretici_sorgula, TC) == hatalar.URETICI_BULUNAMADI
