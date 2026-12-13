"""UC-01 Üretici kaydı — AC-01 … AC-03 (S-01, INV-10)."""
import pytest


def test_ac01_yeni_uretici_kaydi(sistem):
    # Verilen: TC 12345678901 ile kayıtlı üretici yok (sıfırlanmış sistem)
    # Olduğunda
    r = sistem.uretici_kaydet("12345678901", "Ahmet Yılmaz", "05321234567")
    # O zaman
    assert r.basarili
    assert r.veri["ureticiNo"]
    sorgu = sistem.uretici_getir("12345678901")
    assert sorgu.basarili and sorgu.veri["ad"] == "Ahmet Yılmaz"


def test_ac02_ayni_tc_ikinci_kayit_reddedilir(sistem):
    assert sistem.uretici_kaydet("12345678901", "Ahmet Yılmaz", "05321234567").basarili

    r = sistem.uretici_kaydet("12345678901", "Mehmet Demir", "05330000000")

    assert not r.basarili and r.hata == "URETICI_ZATEN_KAYITLI"
    # durum değişmez
    assert sistem.uretici_getir("12345678901").veri["ad"] == "Ahmet Yılmaz"


@pytest.mark.parametrize(
    "tc, beklenen_hata",
    [
        ("1234567890", "GECERSIZ_TC"),     # 10 hane — sınırın altı
        ("12345678901", None),             # 11 hane — sınır (kabul)
        ("123456789012", "GECERSIZ_TC"),   # 12 hane — sınırın üstü
        ("1234567890A", "GECERSIZ_TC"),    # rakam dışı
        ("", "ZORUNLU_ALAN_EKSIK"),        # boş
    ],
    ids=["10-hane", "11-hane", "12-hane", "harfli", "bos"],
)
def test_ac03_tc_bicimi(sistem, tc, beklenen_hata):
    r = sistem.uretici_kaydet(tc, "Ahmet Yılmaz", "05321234567")
    if beklenen_hata is None:
        assert r.basarili
    else:
        assert not r.basarili and r.hata == beklenen_hata
        # durum değişmez: bu TC ile üretici oluşmadı
        if tc:
            assert not sistem.uretici_getir(tc).basarili
