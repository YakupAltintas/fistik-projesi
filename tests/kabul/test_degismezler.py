"""Değişmezler INV-01 … INV-11 — özellik tabanlı kara kutu testi (Hypothesis).

Hypothesis rastgele bir işlem dizisi üretir (geçerli ve geçersiz girdilerle),
diziyi sisteme uygular, sonra değişmezleri YALNIZCA sorgularla denetler.
Bir değişmez bozulursa Hypothesis diziyi en kısa hâline indirger (shrinking).

Kâhinler (H10): sorgu sonuçları, testin kendi tuttuğu kayıt ve Decimal ile
bağımsız hesap. Ürün kodundan hiçbir şey kullanılmaz.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import kurulum as k
from conftest import ORNEK_FIYATLAR, saat

D = Decimal
KURUS = D("0.01")
TC_HAVUZU = ["10000000001", "10000000002", "10000000003"]

islem = st.one_of(
    st.tuples(st.just("kaydet"), st.integers(0, 2)),
    st.tuples(st.just("tart"), st.integers(0, 2),
              st.sampled_from(["0.0", "0.1", "12.5", "500.0", "-1.0", "10.1"])),
    st.tuples(st.just("fiyat"), st.sampled_from([
        ORNEK_FIYATLAR,
        {"BIRINCI": "420.00", "IKINCI": "370.00", "UCUNCU": "300.45"},
        {"BIRINCI": "0.00", "IKINCI": "350.00", "UCUNCU": "300.00"},
    ])),
    st.tuples(st.just("sinif"), st.integers(0, 20),
              st.sampled_from(["BIRINCI", "IKINCI", "UCUNCU", "RET"])),
    st.tuples(st.just("avans"), st.integers(0, 2),
              st.sampled_from(["0.00", "100.00", "4900.00", "10000.00", "50000.00", "50000.01"])),
    st.tuples(st.just("ode"), st.integers(0, 20)),
    st.tuples(st.just("duzelt"), st.integers(0, 20), st.sampled_from(["470.0", "12.0", "0.0"])),
)


def _uygula(s, dizi):
    """Diziyi uygular; testin kendi kaydını (model) döndürür."""
    m = {
        "uretici": {},           # tc -> uretici_no
        "kayit_basarisi": {},    # tc -> başarılı kayıt sayısı (INV-10)
        "avans_kabul": {},       # uretici_no -> kabul edilen avans toplamı (INV-05)
        "teslimatlar": [],       # (teslimat_no, uretici_no)
        "ilk_fiyat": {},         # teslimat_no -> ilk görülen birimFiyatlar (INV-09)
        "odeme_ani": {},         # teslimat_no -> ödeme anındaki görüntü (INV-08)
    }
    for op in dizi:
        tur = op[0]
        if tur == "kaydet":
            tc = TC_HAVUZU[op[1]]
            r = s.uretici_kaydet(tc, f"Üretici {op[1]}", "05320000000")
            if r.basarili:
                m["kayit_basarisi"][tc] = m["kayit_basarisi"].get(tc, 0) + 1
                m["uretici"][tc] = r.veri["ureticiNo"]
        elif tur == "tart":
            tc = TC_HAVUZU[op[1]]
            r = s.teslimat_tart(tc, op[2], "0.0")
            if r.basarili:
                m["teslimatlar"].append((r.veri["teslimatNo"], m["uretici"][tc]))
        elif tur == "fiyat":
            s.fiyat_gir(s.gun, op[1])
        elif tur == "avans":
            tc = TC_HAVUZU[op[1]]
            if tc in m["uretici"]:
                no = m["uretici"][tc]
                if s.avans_ver(no, op[2], k.istek_kimligi()).basarili:
                    m["avans_kabul"][no] = m["avans_kabul"].get(no, D(0)) + D(op[2])
        elif m["teslimatlar"]:
            no = m["teslimatlar"][op[1] % len(m["teslimatlar"])][0]
            if tur == "sinif":
                s.sinif_ver(no, op[2])
            elif tur == "ode":
                if s.odeme_yap(no, k.istek_kimligi()).basarili:
                    m["odeme_ani"][no] = s.teslimat_getir(no).veri
            elif tur == "duzelt":
                s.tartim_duzelt(no, op[2], "0.0", "rastgele düzeltme")
        # her adımdan sonra fiyatı bağlanmış teslimatların ilk fiyatını kaydet
        for no, _ in m["teslimatlar"]:
            if no not in m["ilk_fiyat"]:
                f = s.teslimat_getir(no).veri["birimFiyatlar"]
                if f is not None:
                    m["ilk_fiyat"][no] = f
    return m


def _denetle(s, m):
    teslimatlar = {no: s.teslimat_getir(no).veri for no, _ in m["teslimatlar"]}
    odemeler = {no: s.odemeler(no).veri for no in teslimatlar}

    # INV-10: TC benzersiz
    assert all(n <= 1 for n in m["kayit_basarisi"].values()), "INV-10"

    for no, t in teslimatlar.items():
        # INV-06: net > 0
        assert D(t["netKg"]) > 0, f"INV-06 {no}"
        # INV-02: en fazla bir ödeme
        assert len(odemeler[no]) <= 1, f"INV-02 {no}"
        # INV-03: ödenecek >= 0
        for o in odemeler[no]:
            assert D(o["odenecek"]) >= 0, f"INV-03 {no}"
        # INV-11: değer = net × birim fiyat (yarım yukarı); Ret -> 0
        if t["durum"] == "REDDEDILDI":
            assert D(t["deger"]) == 0, f"INV-11 {no}"
        elif t["durum"] in ("SINIFLANDIRILDI", "ODENDI") and t["birimFiyatlar"]:
            beklenen = (D(t["netKg"]) * D(t["birimFiyatlar"][t["sinif"]])).quantize(KURUS, ROUND_HALF_UP)
            assert D(t["deger"]) == beklenen, f"INV-11 {no}"
        # INV-08: ödenmiş teslimat değişmez
        if no in m["odeme_ani"]:
            assert t == m["odeme_ani"][no], f"INV-08 {no}"
        # INV-09: fiyat bir kez bağlanır
        if no in m["ilk_fiyat"]:
            assert t["birimFiyatlar"] == m["ilk_fiyat"][no], f"INV-09 {no}"

    for tc, uretici_no in m["uretici"].items():
        acik = D(s.uretici_getir(tc).veri["acikAvans"])
        # INV-04: 0 <= açık avans <= 50.000
        assert D(0) <= acik <= D("50000.00"), f"INV-04 {tc}"
        kendi = [no for no, u in m["teslimatlar"] if u == uretici_no]
        dusulen = sum((D(o["dusulenAvans"]) for no in kendi for o in odemeler[no]), D(0))
        odenen = sum((D(o["odenecek"]) for no in kendi for o in odemeler[no]), D(0))
        odenmis_deger = sum((D(teslimatlar[no]["deger"]) for no in kendi
                             if teslimatlar[no]["durum"] == "ODENDI"), D(0))
        # INV-05: avans korunumu
        assert m["avans_kabul"].get(uretici_no, D(0)) == acik + dusulen, f"INV-05 {tc}"
        # INV-01: ödenen + mahsup <= ödenmiş teslimatların değeri
        assert odenen + dusulen <= odenmis_deger, f"INV-01 {tc}"

    # INV-07: stok = Sınıflandırıldı/Ödendi teslimatların sınıf bazında net toplamı
    stok = s.stok().veri
    for sinif in ("BIRINCI", "IKINCI", "UCUNCU"):
        beklenen = sum((D(t["netKg"]) for t in teslimatlar.values()
                        if t["durum"] in ("SINIFLANDIRILDI", "ODENDI") and t["sinif"] == sinif), D(0))
        assert D(stok[sinif]) == beklenen, f"INV-07 {sinif}"


@settings(max_examples=50, deadline=None,
          suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
@given(dizi=st.lists(islem, min_size=1, max_size=25))
def test_degismezler_rastgele_islem_dizisi(sistem, dizi):
    assert sistem.sifirla()
    if sistem.saat_kontrolu:
        sistem.saat_ayarla(saat("08:00:00"))
    model = _uygula(sistem, dizi)
    _denetle(sistem, model)
