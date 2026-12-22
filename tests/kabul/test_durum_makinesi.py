"""DM-1 Teslimat geçiş tablosunun 28 hücresi ve DM-2 Avans (docs/08-durum-makineleri.md).

Hücre türleri:
  geçiş  -> işlem kabul edilir, teslimat yeni duruma geçer
  "—"    -> işlem reddedilir (ya da etkisizdir) ve teslimat DEĞİŞMEZ
  "?"    -> müşteri kararı bekliyor: test atlanır
Koşullu hücrelerde ([fiyat var] / [fiyat yok] gibi) koşulun iki kolu da sınanır.
"""
import pytest

import kurulum as k

YENI_FIYATLAR = {"BIRINCI": "420.00", "IKINCI": "370.00", "UCUNCU": "320.00"}


# --- Başlangıç durumları ------------------------------------------------------
def _baslangic(s, ad):
    u = k.kayitli_uretici(s)
    fiyatli = not ad.endswith("_FIYATSIZ") and not ad.endswith("_DEGERSIZ")
    if fiyatli:
        k.fiyatlari_gir(s)
    no = k.tartilmis_teslimat(s, u, "500.0")
    if ad.startswith("SINIFLANDIRILDI") or ad == "ODENDI":
        assert s.sinif_ver(no, "BIRINCI").basarili
    if ad == "REDDEDILDI":
        assert s.sinif_ver(no, "RET").basarili
    if ad == "ODENDI":
        assert s.odeme_yap(no, k.istek_kimligi()).basarili
    return no


# --- Olaylar ------------------------------------------------------------------
OLAYLAR = {
    "sinif_ver": lambda s, no: s.sinif_ver(no, "IKINCI"),
    "ret_ver": lambda s, no: s.sinif_ver(no, "RET"),
    "fiyat_bagla": lambda s, no: s.fiyat_gir(s.gun, YENI_FIYATLAR),
    "duzelt": lambda s, no: s.tartim_duzelt(no, "470.0", "20.0", "kantar sıfırlanmamıştı"),
    "duzelt_gerekcesiz": lambda s, no: s.tartim_duzelt(no, "470.0", "20.0", ""),
    "ode": lambda s, no: s.odeme_yap(no, k.istek_kimligi()),
}


def gecis(durum, **alanlar):
    return ("gecis", durum, alanlar)


def red(hata):
    return ("red", hata, None)


ETKISIZ = ("etkisiz", None, None)  # işlem başarılı ama teslimata dokunmaz (fiyat girişi)


def atla(gerekce):
    return ("atla", gerekce, None)


TABLO = [
    # ---- Tartıldı -------------------------------------------------------------
    ("T-DM1-02", "TARTILDI", "sinif_ver", gecis("SINIFLANDIRILDI", sinif="IKINCI", deger="175000.00")),
    ("T-DM1-03", "TARTILDI", "ret_ver", gecis("REDDEDILDI")),
    ("T-DM1-04", "TARTILDI_FIYATSIZ", "fiyat_bagla", gecis("TARTILDI", birimFiyatlar=YENI_FIYATLAR)),
    ("T-DM1-10", "TARTILDI", "fiyat_bagla", ETKISIZ),
    ("T-DM1-05", "TARTILDI", "duzelt", gecis("TARTILDI", netKg="450.0")),
    ("T-DM1-11", "TARTILDI", "duzelt_gerekcesiz", red("ZORUNLU_ALAN_EKSIK")),
    ("T-DM1-09", "TARTILDI", "ode", red("GECERSIZ_DURUM")),
    ("—", "TARTILDI", "iptal_et", atla("? — müşteri kararı: B-38")),
    ("—", "TARTILDI", "itiraz_et", atla("— ama sözleşmede itiraz işlemi yok")),
    # ---- Sınıflandırıldı ----------------------------------------------------
    ("T-DM1-12", "SINIFLANDIRILDI", "sinif_ver", red("GECERSIZ_DURUM")),
    ("T-DM1-13", "SINIFLANDIRILDI", "ret_ver", red("GECERSIZ_DURUM")),
    ("T-DM1-06", "SINIFLANDIRILDI_DEGERSIZ", "fiyat_bagla", gecis("SINIFLANDIRILDI", deger="210000.00")),
    ("T-DM1-14", "SINIFLANDIRILDI", "fiyat_bagla", ETKISIZ),
    ("T-DM1-07", "SINIFLANDIRILDI", "duzelt", gecis("SINIFLANDIRILDI", netKg="450.0", deger="180000.00")),
    ("—", "SINIFLANDIRILDI", "duzelt_gerekcesiz", red("ZORUNLU_ALAN_EKSIK")),
    ("T-DM1-08", "SINIFLANDIRILDI", "ode", gecis("ODENDI")),
    ("T-DM1-15", "SINIFLANDIRILDI_DEGERSIZ", "ode", red("DEGER_HESAPLANMADI")),
    ("—", "SINIFLANDIRILDI", "iptal_et", atla("? — müşteri kararı: B-38")),
    ("—", "SINIFLANDIRILDI", "itiraz_et", atla("? — müşteri kararı: B-11")),
    # ---- Reddedildi ----------------------------------------------------------
    ("T-DM1-16", "REDDEDILDI", "sinif_ver", red("GECERSIZ_DURUM")),
    ("—", "REDDEDILDI", "ret_ver", red("GECERSIZ_DURUM")),
    ("—", "REDDEDILDI", "fiyat_bagla", ETKISIZ),
    ("T-DM1-18", "REDDEDILDI", "duzelt", red("GECERSIZ_DURUM")),
    ("T-DM1-17", "REDDEDILDI", "ode", red("GECERSIZ_DURUM")),
    ("—", "REDDEDILDI", "iptal_et", atla("? — müşteri kararı: B-07")),
    ("—", "REDDEDILDI", "itiraz_et", atla("? — müşteri kararı: B-39")),
    # ---- Ödendi -------------------------------------------------------------
    ("T-DM1-21", "ODENDI", "sinif_ver", red("GECERSIZ_DURUM")),
    ("—", "ODENDI", "ret_ver", red("GECERSIZ_DURUM")),
    ("—", "ODENDI", "fiyat_bagla", ETKISIZ),
    ("T-DM1-20", "ODENDI", "duzelt", red("GECERSIZ_DURUM")),
    ("T-DM1-19", "ODENDI", "ode", red("ZATEN_ODENDI")),
    ("—", "ODENDI", "iptal_et", atla("? — müşteri kararı: B-26")),
    ("—", "ODENDI", "itiraz_et", atla("? — müşteri kararı: B-11")),
]


@pytest.mark.parametrize(
    "no_, baslangic, olay, beklenen",
    TABLO,
    ids=[f"{b}-x-{o}" for _, b, o, _ in TABLO],
)
def test_dm1_gecis_tablosu(sistem, no_, baslangic, olay, beklenen):
    tur, deger, alanlar = beklenen
    if tur == "atla":
        pytest.skip(deger)

    no = _baslangic(sistem, baslangic)
    once = sistem.teslimat_getir(no).veri

    r = OLAYLAR[olay](sistem, no)
    sonra = sistem.teslimat_getir(no).veri

    if tur == "gecis":
        assert r.basarili, r.hata
        assert sonra["durum"] == deger
        for alan, beklenen_deger in alanlar.items():
            assert sonra[alan] == beklenen_deger, alan
    elif tur == "red":
        assert not r.basarili and r.hata == deger
        assert sonra == once  # durum ve bütün alanlar değişmez
    elif tur == "etkisiz":
        assert r.basarili  # fiyat girişinin kendisi geçerli
        assert sonra == once  # ama bu teslimata dokunmaz (INV-09)


# --- DM-2 Avans ----------------------------------------------------------------
def test_dm2_05_kapanan_avanstan_mahsup_yapilmaz(sistem):
    """T-DM2-05: avans hak edişe eşit kapandıktan sonraki ödemede düşülen 0,00."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    ilk = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")    # hak ediş 4.900,00
    ikinci = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")
    k.avans_ver(sistem, u, "4900.00")

    assert sistem.odeme_yap(ilk, k.istek_kimligi()).veri["dusulenAvans"] == "4900.00"
    assert k.acik_avans(sistem, u) == "0.00"

    r = sistem.odeme_yap(ikinci, k.istek_kimligi())
    assert r.veri["dusulenAvans"] == "0.00"
    assert r.veri["odenecek"] == "4900.00"
