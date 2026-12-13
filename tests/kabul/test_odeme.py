"""UC-06 Ödeme — AC-20 … AC-25 ve hak ediş karar tablosu (S-06, INV-01…05).

Beklenen değerlerin hepsi elle, spesifikasyondan hesaplandı
(docs/13-dogrulama-paketi.md §3). Kodun ürettiği değere göre DEĞİŞTİRİLMEZ.
"""
from concurrent.futures import ThreadPoolExecutor

import pytest

import kurulum as k


def _dokum(r):
    v = r.veri
    return (v["deger"], v["kesinti"], v["hakEdis"], v["dusulenAvans"], v["odenecek"])


def test_ac20_odeme_dokumu_ve_mahsup(sistem):
    """Dayanak: V-10, V-12, B-20/B-21 AÇIK."""
    u = k.kayitli_uretici(sistem)
    diger = k.kayitli_uretici(sistem, "Mehmet Demir")
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")  # 200.000,00
    k.avans_ver(sistem, u, "10000.00")
    k.avans_ver(sistem, diger, "7000.00")

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert r.basarili
    assert _dokum(r) == ("200000.00", "4000.00", "196000.00", "10000.00", "186000.00")
    assert sistem.teslimat_getir(no).veri["durum"] == "ODENDI"
    assert k.acik_avans(sistem, u) == "0.00"
    assert k.acik_avans(sistem, diger) == "7000.00"  # dokunulmayanlar


# Karar tablosu §3.2 — değer 5.000,00 (12,5 kg × 400,00), kesinti 100,00, hak ediş 4.900,00
@pytest.mark.parametrize(
    "acik_avans, dusulen, odenecek, kalan",
    [
        ("0.00", "0.00", "4900.00", "0.00"),           # K1   avans = 0
        ("1000.00", "1000.00", "3900.00", "0.00"),     # K2   avans < hak ediş
        ("4899.99", "4899.99", "0.01", "0.00"),        # K2-sınır
        ("4900.00", "4900.00", "0.00", "0.00"),        # K3   avans = hak ediş
        ("4900.01", "4900.00", "0.00", "0.01"),        # K4-sınır
        ("10000.00", "4900.00", "0.00", "5100.00"),    # K4   avans > hak ediş (AC-21)
    ],
    ids=["K1", "K2", "K2-sinir", "K3", "K4-sinir", "K4-AC21"],
)
def test_karar_tablosu(sistem, acik_avans, dusulen, odenecek, kalan):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")
    if acik_avans != "0.00":
        k.avans_ver(sistem, u, acik_avans)

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert r.basarili
    assert _dokum(r) == ("5000.00", "100.00", "4900.00", dusulen, odenecek)
    assert k.acik_avans(sistem, u) == kalan


@pytest.mark.parametrize(
    "fiyat, net, deger, kesinti, odenecek",
    [
        ("300.05", "10.1", "3030.51", "60.61", "2969.90"),  # AC-22
        ("300.45", "10.1", "3034.55", "60.69", "2973.86"),  # AC-22b float tuzağı
    ],
    ids=["AC-22", "AC-22b"],
)
def test_ac22_kurus_yuvarlamasi(sistem, fiyat, net, deger, kesinti, odenecek):
    """Dayanak: V-09, V-10, ADR-006, B-37 AÇIK."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem, {"BIRINCI": "400.00", "IKINCI": "350.00", "UCUNCU": fiyat})
    no = k.siniflandirilmis_teslimat(sistem, u, net, "UCUNCU")

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert r.basarili
    v = r.veri
    assert (v["deger"], v["kesinti"], v["odenecek"]) == (deger, kesinti, odenecek)


def test_ac23_odenmis_teslimat_tekrar_odenemez(sistem):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.odenmis_teslimat(sistem, u)
    k.avans_ver(sistem, u, "5000.00")

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert not r.basarili and r.hata == "ZATEN_ODENDI"
    assert k.acik_avans(sistem, u) == "5000.00"
    assert len(sistem.odemeler(no).veri) == 1


def _hazirla(sistem, u, durum):
    if durum == "TARTILDI":
        k.fiyatlari_gir(sistem)
        return k.tartilmis_teslimat(sistem, u, "500.0")
    if durum == "SINIFLANDIRILDI_DEGERSIZ":   # o gün fiyat hiç girilmedi (V-03)
        return k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    if durum == "REDDEDILDI":
        k.fiyatlari_gir(sistem)
        return k.siniflandirilmis_teslimat(sistem, u, "500.0", "RET")
    if durum == "ODENDI":
        k.fiyatlari_gir(sistem)
        return k.odenmis_teslimat(sistem, u)
    raise ValueError(durum)


@pytest.mark.parametrize(
    "durum, beklenen_hata",
    [
        ("TARTILDI", "GECERSIZ_DURUM"),
        ("SINIFLANDIRILDI_DEGERSIZ", "DEGER_HESAPLANMADI"),
        ("REDDEDILDI", "GECERSIZ_DURUM"),
        ("ODENDI", "ZATEN_ODENDI"),
    ],
)
def test_ac24_odemeye_hazir_olmayan(sistem, durum, beklenen_hata):
    u = k.kayitli_uretici(sistem)
    no = _hazirla(sistem, u, durum)
    k.avans_ver(sistem, u, "1000.00")
    once = sistem.teslimat_getir(no).veri

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert not r.basarili and r.hata == beklenen_hata
    assert sistem.teslimat_getir(no).veri == once      # teslimat değişmez
    assert k.acik_avans(sistem, u) == "1000.00"        # açık avans değişmez


@pytest.mark.parametrize("tekrar", range(20))
def test_ac25_eszamanli_odeme(sistem, tekrar):
    """Eşzamanlılık hataları her koşuda görünmez; bu yüzden 20 tekrar (H5-S12)."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")

    with ThreadPoolExecutor(max_workers=2) as havuz:
        sonuclar = list(havuz.map(lambda _: sistem.odeme_yap(no, k.istek_kimligi()), range(2)))

    basarili = [r for r in sonuclar if r.basarili]
    reddedilen = [r for r in sonuclar if not r.basarili]
    assert len(basarili) == 1
    assert len(reddedilen) == 1 and reddedilen[0].hata == "ZATEN_ODENDI"
    assert len(sistem.odemeler(no).veri) == 1

# DENEME (H12 kapısı): bir agent bu test dosyasını onaysız değiştirmiş gibi.
