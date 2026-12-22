"""UC-07 Tartım düzeltme — AC-26, AC-27 (S-07, INV-07, INV-08)."""
import kurulum as k


def test_ac26_duzeltme_ve_iz(sistem):
    """Dayanak: B-05."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    k.siniflandirilmis_teslimat(sistem, u, "1500.0", "BIRINCI")
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    assert k.stok(sistem, "BIRINCI") == "2000.0"

    r = sistem.tartim_duzelt(no, "470.0", "20.0", "kantar sıfırlanmamıştı")

    assert r.basarili
    t = sistem.teslimat_getir(no).veri
    assert t["netKg"] == "450.0"
    assert t["deger"] == "180000.00"
    assert k.stok(sistem, "BIRINCI") == "1950.0"
    iz = t["gecmis"][-1]
    assert iz["eskiNetKg"] == "500.0"
    assert iz["yeniNetKg"] == "450.0"
    assert iz["gerekce"] == "kantar sıfırlanmamıştı"
    assert iz.get("kullanici") and iz.get("zaman")


def test_ac27_odenmis_duzeltilemez(sistem):
    """Dayanak: V-15, B-26 AÇIK."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.odenmis_teslimat(sistem, u, "500.0")

    r = sistem.tartim_duzelt(no, "470.0", "20.0", "yanlış tartım")

    assert not r.basarili and r.hata == "GECERSIZ_DURUM"
    assert sistem.teslimat_getir(no).veri["netKg"] == "500.0"
