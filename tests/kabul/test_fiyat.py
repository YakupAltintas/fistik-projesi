"""UC-03 Günlük fiyat — AC-11 … AC-13 (S-03)."""
import pytest

from conftest import ORNEK_FIYATLAR, saat
import kurulum as k


def test_ac11_fiyat_girilince_fiyatsiz_teslimat_fiyat_alir(saatli_sistem):
    s = saatli_sistem
    u = k.kayitli_uretici(s)
    s.saat_ayarla(saat("10:00:00"))
    no = k.tartilmis_teslimat(s, u, "500.0")
    assert s.teslimat_getir(no).veri["birimFiyatlar"] is None

    s.saat_ayarla(saat("11:00:00"))
    k.fiyatlari_gir(s)

    assert s.teslimat_getir(no).veri["birimFiyatlar"] == ORNEK_FIYATLAR


@pytest.mark.parametrize(
    "fiyat, kabul",
    [("0.00", False), ("0.01", True), ("-5.00", False), ("400.005", False)],
    ids=["sifir", "en-kucuk", "negatif", "kurustan-hassas"],
)
def test_ac12_fiyat_sinirlari(sistem, fiyat, kabul):
    r = sistem.fiyat_gir(sistem.gun, {**ORNEK_FIYATLAR, "BIRINCI": fiyat})
    if kabul:
        assert r.basarili
    else:
        assert not r.basarili and r.hata == "GECERSIZ_FIYAT"
        # o günün fiyatları değişmez (hiç girilmemişti)
        assert not sistem.fiyatlar_getir(sistem.gun).basarili


def test_ac13_eksik_sinif_fiyati(sistem):
    r = sistem.fiyat_gir(sistem.gun, {"BIRINCI": "400.00", "IKINCI": "350.00"})
    assert not r.basarili and r.hata == "EKSIK_SINIF_FIYATI"
    assert not sistem.fiyatlar_getir(sistem.gun).basarili  # hiçbir fiyat kaydedilmedi
