"""UC-04 Kalite sınıflandırması — AC-14 … AC-16 (S-04, INV-07, INV-11)."""
from decimal import Decimal

import kurulum as k


def test_ac14_siniflandirma_deger_ve_stok(sistem):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    # Verilen: 2. sınıf stoku 1.000,0 kg
    k.siniflandirilmis_teslimat(sistem, u, "1000.0", "IKINCI")
    assert k.stok(sistem, "IKINCI") == "1000.0"
    no = k.tartilmis_teslimat(sistem, u, "500.0")

    assert sistem.sinif_ver(no, "IKINCI").basarili

    t = sistem.teslimat_getir(no).veri
    assert t["durum"] == "SINIFLANDIRILDI"
    assert t["deger"] == "175000.00"
    assert k.stok(sistem, "IKINCI") == "1500.0"


def test_ac15_ret_degersiz_stoka_girmez(sistem):
    """Dayanak: V-07, B-07 AÇIK."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    k.siniflandirilmis_teslimat(sistem, u, "3000.0", "BIRINCI")
    assert k.stok(sistem) == "3000.0"
    no = k.tartilmis_teslimat(sistem, u, "500.0")

    assert sistem.sinif_ver(no, "RET").basarili

    t = sistem.teslimat_getir(no).veri
    assert t["durum"] == "REDDEDILDI"
    assert Decimal(t["deger"]) == Decimal("0.00")
    assert k.stok(sistem) == "3000.0"


def test_ac16_yeniden_siniflandirma_reddedilir(sistem):
    """Dayanak: V-07, B-11 AÇIK (itiraz süreci)."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")

    r = sistem.sinif_ver(no, "UCUNCU")

    assert not r.basarili and r.hata == "GECERSIZ_DURUM"
    t = sistem.teslimat_getir(no).veri
    assert t["sinif"] == "BIRINCI" and t["deger"] == "200000.00"
