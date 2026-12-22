"""M-11 Takvim ve K-05 Saat."""
from datetime import date, datetime, timedelta, timezone

from fistik.kenar.saat import AyarlanabilirSaat
from fistik.merkez import takvim


def test_gun_turkiye_saatine_gore():
    # UTC 21:30 = TR 00:30 ertesi gün
    an = datetime(2026, 9, 14, 21, 30, tzinfo=timezone.utc)
    assert takvim.gunu(an) == date(2026, 9, 15)


def test_tarih_coz():
    assert takvim.tarih_coz("2026-09-15") == date(2026, 9, 15)
    assert takvim.tarih_coz("2026-13-01") is None
    assert takvim.tarih_coz("20260915") is None


def test_siralama_anahtari_zaman_sirasini_korur():
    a = datetime(2026, 9, 15, 14, 0, 0, tzinfo=takvim.TURKIYE)
    b = a + timedelta(microseconds=1)
    assert takvim.siralama_anahtari(a) < takvim.siralama_anahtari(b)


def test_ayarlanabilir_saat_dondurulur_ve_sifirlanir():
    s = AyarlanabilirSaat()
    an = takvim.an_coz("2026-09-15T14:00:00+03:00")
    s.ayarla(an)
    assert s.simdi() == an and s.simdi() == an
    s.ayarla(None)
    assert s.simdi() != an
