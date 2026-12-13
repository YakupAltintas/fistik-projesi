"""UC-05 Avans — AC-17 … AC-19 (S-05, INV-04)."""
import pytest

import kurulum as k


def test_ac17_avans_acik_avansi_artirir(sistem):
    u = k.kayitli_uretici(sistem)
    assert k.acik_avans(sistem, u) == "0.00"
    r = sistem.avans_ver(u["no"], "10000.00", k.istek_kimligi())
    assert r.basarili
    assert k.acik_avans(sistem, u) == "10000.00"


@pytest.mark.parametrize(
    "yeni_avans, beklenen_hata, beklenen_acik",
    [
        ("0.01", None, "40000.01"),                          # sınırın altı
        ("10000.00", None, "50000.00"),                      # tam sınır
        ("10000.01", "AVANS_SINIRI_ASILDI", "40000.00"),     # sınırın üstü
        ("0.00", "GECERSIZ_TUTAR", "40000.00"),              # sıfır
        ("-100.00", "GECERSIZ_TUTAR", "40000.00"),           # negatif
    ],
    ids=["0.01", "tam-sinir", "sinir+0.01", "sifir", "negatif"],
)
def test_ac18_avans_siniri(sistem, yeni_avans, beklenen_hata, beklenen_acik):
    """Dayanak: V-11, B-17 AÇIK."""
    u = k.kayitli_uretici(sistem)
    k.avans_ver(sistem, u, "40000.00")

    r = sistem.avans_ver(u["no"], yeni_avans, k.istek_kimligi())

    if beklenen_hata:
        assert not r.basarili and r.hata == beklenen_hata
    else:
        assert r.basarili
    assert k.acik_avans(sistem, u) == beklenen_acik


def test_ac19_ayni_istek_iki_kez_islenmez(sistem):
    u = k.kayitli_uretici(sistem)
    kimlik = k.istek_kimligi()
    birinci = sistem.avans_ver(u["no"], "10000.00", kimlik)
    ikinci = sistem.avans_ver(u["no"], "10000.00", kimlik)
    assert birinci.basarili and ikinci.basarili
    assert k.acik_avans(sistem, u) == "10000.00"
