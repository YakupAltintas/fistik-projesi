"""M-13 Satış: beklenen değerler docs/06 AC-28 … AC-31, docs/09 S-08, INV-07 ve INV-12'den gelir."""
from __future__ import annotations

import random
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from conftest import ORNEK, an
from fistik.merkez.hatalar import IsHatasi
from fistik.merkez.kalite import KaliteSinifi as K

TC = "10000000146"
A, B = 1, 2  # `depolu` fikstürünün kaydettiği alıcıların numaraları


@pytest.fixture
def depolu(sistem):
    """1. sınıfta 100,0 kg, 2. sınıfta 50,0 kg; 10,0 kg da sınıf bekliyor."""
    sistem.fiyat_gir("2026-09-15", ORNEK)
    sistem.uretici_kaydet(TC, "Ali Kara", "05321234567")
    sistem.t1 = sistem.teslimat_tart(TC, "100.0", "0.0")
    sistem.sinif_ver(sistem.t1.no, "BIRINCI")
    sistem.sinif_ver(sistem.teslimat_tart(TC, "50.0", "0.0").no, "IKINCI")
    sistem.teslimat_tart(TC, "10.0", "0.0")
    assert (sistem.alici_kaydet("Güneş Kuruyemiş", "").no, sistem.alici_kaydet("Ova Gıda", "").no) == (A, B)
    return sistem


def _kod(islem, *a) -> str:
    with pytest.raises(IsHatasi) as h:
        islem(*a)
    return h.value.kod


def _satislar(s):
    return s.satis_listesi(None, None)


def test_satis_stoku_azaltir(depolu, saat):  # AC-28
    saat.ayarla(an("10:30:00"))
    x = depolu.satis_yap(A, "BIRINCI", "40.0", "500.00", "k1")
    assert (x.alici_no, x.sinif, x.kg, x.birim_fiyat, x.tutar) == (
        A, K.BIRINCI, Decimal("40.0"), Decimal("500.00"), Decimal("20000.00"))
    assert x.zaman == an("10:30:00")
    assert depolu.stok() == {K.BIRINCI: Decimal("60.0"), K.IKINCI: Decimal("50.0"), K.UCUNCU: Decimal("0")}
    assert _satislar(depolu) == [x]


def test_tutar_kurusa_yarim_yukari_yuvarlanir(depolu):
    assert depolu.satis_yap(A, "BIRINCI", "10.1", "300.45", "k").tutar == Decimal("3034.55")  # 3034,545


def test_stokun_tamami_satilabilir(depolu):  # AC-29, 1. satır
    depolu.satis_yap(A, "BIRINCI", "100.0", "500.00", "k")
    assert depolu.stok()[K.BIRINCI] == Decimal("0")


@pytest.mark.parametrize("sinif, kg", [("BIRINCI", "100.1"), ("IKINCI", "50.1"), ("UCUNCU", "0.1")])
def test_stoktan_fazlasi_satilamaz(depolu, sinif, kg):  # AC-29, 2. satır; başka sınıfın stoku ve bekleyen ürün sayılmaz
    once = depolu.stok()
    assert _kod(depolu.satis_yap, A, sinif, kg, "500.00", "k") == "STOK_YETERSIZ"
    assert depolu.stok() == once and _satislar(depolu) == []


@pytest.mark.parametrize("alici, sinif, kg, fiyat, kimlik, kod", [
    (99, "BIRINCI", "1.0", "500.00", "k", "ALICI_BULUNAMADI"),  # AC-32
    (None, "BIRINCI", "1.0", "500.00", "k", "ALICI_BULUNAMADI"),
    (A, None, "1.0", "500.00", "k", "ZORUNLU_ALAN_EKSIK"),
    (A, "BIRINCI", "", "500.00", "k", "ZORUNLU_ALAN_EKSIK"),
    (A, "BIRINCI", "1.0", None, "k", "ZORUNLU_ALAN_EKSIK"),
    (A, "BIRINCI", "1.0", "500.00", "", "ZORUNLU_ALAN_EKSIK"),
    (A, "RET", "1.0", "500.00", "k", "GECERSIZ_SINIF"),
    (A, "DORDUNCU", "1.0", "500.00", "k", "GECERSIZ_SINIF"),
    (A, "BIRINCI", "0", "500.00", "k", "GECERSIZ_AGIRLIK"),
    (A, "BIRINCI", "-1.0", "500.00", "k", "GECERSIZ_AGIRLIK"),
    (A, "BIRINCI", "1.05", "500.00", "k", "GECERSIZ_AGIRLIK"),
    (A, "BIRINCI", "bir", "500.00", "k", "GECERSIZ_AGIRLIK"),
    (A, "BIRINCI", "1.0", "0", "k", "GECERSIZ_FIYAT"),
    (A, "BIRINCI", "1.0", "500.001", "k", "GECERSIZ_FIYAT"),
])
def test_gecersiz_girdi_hicbir_seyi_degistirmez(depolu, alici, sinif, kg, fiyat, kimlik, kod):
    once = depolu.stok()
    assert _kod(depolu.satis_yap, alici, sinif, kg, fiyat, kimlik) == kod
    assert depolu.stok() == once and _satislar(depolu) == []


def test_tekrarlanan_istek_bir_kez_satar(depolu):  # AC-30
    ilk = depolu.satis_yap(A, "BIRINCI", "60.0", "500.00", "k")
    # stokta 40 kg kaldı: tekrar istek yetersiz stok hatası değil, ilk satışı döner
    assert depolu.satis_yap(A, "BIRINCI", "60.0", "500.00", "k") == ilk
    assert depolu.stok()[K.BIRINCI] == Decimal("40.0") and len(_satislar(depolu)) == 1


@pytest.mark.parametrize("farkli", [(B, "BIRINCI", "10.0", "500.00"), (A, "IKINCI", "10.0", "500.00"),
                                    (A, "BIRINCI", "20.0", "500.00"), (A, "BIRINCI", "10.0", "501.00")])
def test_ayni_kimlikle_farkli_satis_reddedilir(depolu, farkli):  # S-08 "Tekrar"
    depolu.satis_yap(A, "BIRINCI", "10.0", "500.00", "k")
    assert _kod(depolu.satis_yap, *farkli, "k") == "ISTEK_KIMLIGI_KULLANILDI"
    assert len(_satislar(depolu)) == 1


def test_eszamanli_iki_satistan_biri_kabul_edilir(depolu):  # AC-30, INV-12
    def sat(i):
        try:
            depolu.satis_yap(A, "BIRINCI", "60.0", "500.00", f"k{i}")
            return "TAMAM"
        except IsHatasi as h:
            return h.kod
    with ThreadPoolExecutor(2) as havuz:
        assert sorted(havuz.map(sat, range(2))) == ["STOK_YETERSIZ", "TAMAM"]
    assert depolu.stok()[K.BIRINCI] == Decimal("40.0")


def test_duzeltme_stoku_eksiye_dusuremez(depolu):  # AC-31
    depolu.satis_yap(A, "BIRINCI", "80.0", "500.00", "k")
    assert _kod(depolu.tartim_duzelt, depolu.t1.no, "70.0", "0.0", "kantar") == "STOK_YETERSIZ"
    t, gecmis = depolu.teslimat_sorgula(depolu.t1.no)
    assert (t.net_kg, gecmis, depolu.stok()[K.BIRINCI]) == (Decimal("100.0"), [], Decimal("20.0"))


def test_duzeltme_stok_yetiyorsa_yapilir(depolu):
    depolu.satis_yap(A, "BIRINCI", "80.0", "500.00", "k")
    depolu.tartim_duzelt(depolu.t1.no, "80.0", "0.0", "kantar")  # tam sınır: stok 0,0
    assert depolu.stok()[K.BIRINCI] == Decimal("0")


def test_satis_teslimati_ve_odemeyi_etkilemez(depolu):  # S-08 "Dokunulmayanlar"
    depolu.satis_yap(A, "BIRINCI", "100.0", "500.00", "k")
    assert depolu.teslimat_sorgula(depolu.t1.no)[0].deger == Decimal("40000.00")
    assert depolu.odeme_yap(depolu.t1.no, "o1").odenecek == Decimal("39200.00")
    assert depolu.stok()[K.BIRINCI] == Decimal("0")  # ödeme stoku değiştirmez


def test_raporlar_satisi_gosterir(depolu, saat):
    depolu.satis_yap(A, "BIRINCI", "40.0", "500.00", "k1")
    saat.ayarla(an("09:00:00", "2026-09-16"))
    y = depolu.satis_yap(B, "BIRINCI", "10.0", "600.00", "k2")
    r = depolu.stok_raporu().siniflar[K.BIRINCI]
    assert (r.giren_kg, r.satilan_kg, r.kg, r.satis_tutari) == (
        Decimal("100.0"), Decimal("50.0"), Decimal("50.0"), Decimal("26000.00"))
    assert depolu.satis_listesi("2026-09-16", "2026-09-16") == [y]
    d = depolu.donem_raporu("2026-09-15", "2026-09-15").satis
    assert (d.adet, d.kg, d.tutar) == (1, Decimal("40.0"), Decimal("20000.00"))


def test_rastgele_islemlerde_stok_tutarli(depolu):
    """INV-07: stok = giren − satılan; INV-12: hiç eksiye düşmez."""
    r = random.Random(20261222)
    for i in range(120):
        try:
            if r.random() < 0.4:
                t = depolu.teslimat_tart(TC, f"{r.randint(1, 900) / 10:.1f}", "0.0")
                depolu.sinif_ver(t.no, r.choice(list(K)).value)
            elif r.random() < 0.3:
                depolu.tartim_duzelt(depolu.t1.no, f"{r.randint(1, 1500) / 10:.1f}", "0.0", "deneme")
            else:
                depolu.satis_yap(A, r.choice(list(K)).value, f"{r.randint(1, 900) / 10:.1f}", "500.00", f"r{i}")
        except IsHatasi as h:
            assert h.kod == "STOK_YETERSIZ"
        stok = depolu.stok()
        teslimatlar = depolu.teslimat_listesi(None, None)
        for k in K:
            giren = sum((t.net_kg for t in teslimatlar if t.sinif is k), Decimal("0"))
            satilan = sum((x.kg for x in _satislar(depolu) if x.sinif is k), Decimal("0"))
            assert stok[k] == giren - satilan >= 0


def test_sifirla_satislari_da_siler(depolu):
    depolu.satis_yap(A, "BIRINCI", "1.0", "500.00", "k")
    depolu.sifirla()
    assert _satislar(depolu) == []
