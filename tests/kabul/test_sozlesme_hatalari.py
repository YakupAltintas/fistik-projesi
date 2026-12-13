"""Hafta 10'da sözleşme taslağına eklenen hata kodları ve hata önceliği.

Kaynak: docs/12-c4-ve-arayuz.md §4 "Genel kurallar":
  - Hata önceliği: yoldaki kaynak yok (404) → girdi geçersiz (422) → durum/çakışma (409)
  - GECERSIZ_SINIF, GECERSIZ_TARIH; eksik istekKimligi → ZORUNLU_ALAN_EKSIK
  - (Hafta 11) Boş alan kuralı: boş / null zorunlu alan → ZORUNLU_ALAN_EKSIK

DİKKAT (bağımsızlık notu, docs/16 §5): Bu kurallar geliştirici agent'ın raporundaki
boşluk bildirimlerinden sonra spesifikasyona yazıldı. Beklenen değerler artık
spesifikasyondadır; kod değişirse bu testler değil, önce spesifikasyon tartışılır.
"""
import pytest

import kurulum as k


# --- Ek hata kodları ------------------------------------------------------------
# Boş sınıf Hafta 11'den beri "boş alan kuralı"na giriyor (aşağıda), burada yalnızca DOLU ama geçersiz adlar
@pytest.mark.parametrize("sinif", ["DORDUNCU", "birinci", "1"])
def test_gecersiz_sinif(sistem, sinif):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.tartilmis_teslimat(sistem, u, "500.0")
    once = sistem.teslimat_getir(no).veri

    r = sistem.sinif_ver(no, sinif)

    assert not r.basarili and r.http_kodu == 422 and r.hata == "GECERSIZ_SINIF"
    assert sistem.teslimat_getir(no).veri == once


@pytest.mark.parametrize("tarih", ["2026-13-01", "2026-02-30", "15.09.2026", "bugun"])
def test_gecersiz_tarih(sistem, tarih):
    r = sistem.fiyat_gir(tarih, {"BIRINCI": "400.00", "IKINCI": "350.00", "UCUNCU": "300.00"})
    assert not r.basarili and r.http_kodu == 422 and r.hata == "GECERSIZ_TARIH"


def test_avans_istek_kimligi_eksik(sistem):
    u = k.kayitli_uretici(sistem)
    r = sistem.avans_ver(u["no"], "1000.00", "")
    assert not r.basarili and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert k.acik_avans(sistem, u) == "0.00"


def test_odeme_istek_kimligi_eksik(sistem):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    r = sistem.odeme_yap(no, "")
    assert not r.basarili and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert sistem.teslimat_getir(no).veri["durum"] == "SINIFLANDIRILDI"
    assert sistem.odemeler(no).veri == []


# --- Hata önceliği: 404 → 422 → 409 -----------------------------------------------
def test_oncelik_kaynak_yok_girdi_hatasindan_once(sistem):
    """Var olmayan teslimata geçersiz ağırlıkla düzeltme → 404."""
    r = sistem.tartim_duzelt("T999999", "-1.0", "0.0", "")
    assert not r.basarili and r.http_kodu == 404 and r.hata == "TESLIMAT_BULUNAMADI"


@pytest.mark.parametrize("baslangic", ["REDDEDILDI", "ODENDI"])
def test_oncelik_girdi_hatasi_durum_hatasindan_once(sistem, baslangic):
    """Düzeltilemeyen durumdaki teslimata gerekçesiz düzeltme → 422, 409 değil."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    if baslangic == "REDDEDILDI":
        no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "RET")
    else:
        no = k.odenmis_teslimat(sistem, u)
    once = sistem.teslimat_getir(no).veri

    gerekcesiz = sistem.tartim_duzelt(no, "470.0", "20.0", "")
    gecersiz_agirlik = sistem.tartim_duzelt(no, "20.0", "20.0", "kantar hatası")
    gecerli = sistem.tartim_duzelt(no, "470.0", "20.0", "kantar hatası")

    assert (gerekcesiz.http_kodu, gerekcesiz.hata) == (422, "ZORUNLU_ALAN_EKSIK")
    assert (gecersiz_agirlik.http_kodu, gecersiz_agirlik.hata) == (422, "GECERSIZ_AGIRLIK")
    assert (gecerli.http_kodu, gecerli.hata) == (409, "GECERSIZ_DURUM")
    assert sistem.teslimat_getir(no).veri == once


def test_oncelik_odemede_teslimat_yok(sistem):
    r = sistem.odeme_yap("T999999", "")
    assert not r.basarili and r.http_kodu == 404 and r.hata == "TESLIMAT_BULUNAMADI"


# --- Boş alan kuralı (docs/12 §4, Hafta 11; kullanıcı onayı 2026-12-08) --------------
# "Boş, null ya da gönderilmemiş zorunlu alan → 422 ZORUNLU_ALAN_EKSIK; dolu ama geçersiz
# değer → alana özgü kod." Bağımsızlık notu (docs/16 §5, §7.4-D): kural kodun zaten
# gösterdiği davranışla aynı; bu testler bağımsız kâhin değil, REGRESYON testidir.
BOSLAR = pytest.mark.parametrize("bos", ["", "   ", None], ids=["bos", "bosluk", "null"])


@BOSLAR
def test_bos_alan_avans_tutari(sistem, bos):
    u = k.kayitli_uretici(sistem)
    r = sistem.avans_ver(u["no"], bos, k.istek_kimligi())
    assert not r.basarili and r.http_kodu == 422 and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert k.acik_avans(sistem, u) == "0.00"


@BOSLAR
@pytest.mark.parametrize("alan", ["brut", "dara"])
def test_bos_alan_tartim_agirligi(sistem, alan, bos):
    u = k.kayitli_uretici(sistem)
    agirlik = {"brut": "500.0", "dara": "20.0", alan: bos}
    r = sistem.teslimat_tart(u["tc"], agirlik["brut"], agirlik["dara"])
    assert not r.basarili and r.http_kodu == 422 and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert sistem.uretici_teslimatlari(u["no"]).veri == []  # teslimat oluşmadı


@BOSLAR
def test_bos_alan_sinif(sistem, bos):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.tartilmis_teslimat(sistem, u, "500.0")
    once = sistem.teslimat_getir(no).veri

    r = sistem.sinif_ver(no, bos)

    assert not r.basarili and r.http_kodu == 422 and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert sistem.teslimat_getir(no).veri == once


@BOSLAR
def test_bos_alan_duzeltme_agirligi(sistem, bos):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    once = sistem.teslimat_getir(no).veri

    r = sistem.tartim_duzelt(no, bos, "20.0", "kantar sıfırlanmamıştı")

    assert not r.basarili and r.http_kodu == 422 and r.hata == "ZORUNLU_ALAN_EKSIK"
    assert sistem.teslimat_getir(no).veri == once
