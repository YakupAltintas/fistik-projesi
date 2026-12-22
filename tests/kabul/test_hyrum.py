"""Hyrum sabitleme testleri (docs/12-c4-ve-arayuz.md §5).

Sözleşmeye taşıdığımız "gözlenebilen" davranışları sabitler; agent bir
modülü yeniden ürettiğinde bu davranışlar sessizce değişirse fark ederiz.
"""
import re

import kurulum as k

PARA = re.compile(r"^-?\d+\.\d{2}$")
AGIRLIK = re.compile(r"^\d+\.\d$")


def test_hy01_teslimat_listesi_tartim_sirasinda(sistem):
    u = k.kayitli_uretici(sistem)
    for net in ("300.0", "200.0", "100.0"):
        k.tartilmis_teslimat(sistem, u, net)
    liste = sistem.uretici_teslimatlari(u["no"]).veri
    assert [t["netKg"] for t in liste] == ["300.0", "200.0", "100.0"]


def test_hy02_para_ve_agirlik_sabit_basamakli_metin(sistem):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    r = sistem.odeme_yap(no, k.istek_kimligi())

    for alan in ("deger", "kesinti", "hakEdis", "dusulenAvans", "odenecek"):
        assert isinstance(r.veri[alan], str) and PARA.match(r.veri[alan]), alan
    t = sistem.teslimat_getir(no).veri
    assert isinstance(t["netKg"], str) and AGIRLIK.match(t["netKg"])
    assert PARA.match(k.acik_avans(sistem, u))


def test_hy03_fiyatsiz_teslimatta_alanlar_var_ve_null(sistem):
    u = k.kayitli_uretici(sistem)
    no = k.tartilmis_teslimat(sistem, u, "500.0")  # o gün fiyat girilmedi
    t = sistem.teslimat_getir(no).veri
    assert "birimFiyatlar" in t and t["birimFiyatlar"] is None
    assert "deger" in t and t["deger"] is None


def test_hy04_ayni_istek_kimligi_ilk_cevabi_doner(sistem):
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    kimlik = k.istek_kimligi()

    ilk = sistem.odeme_yap(no, kimlik)
    tekrar = sistem.odeme_yap(no, kimlik)

    assert ilk.basarili and tekrar.basarili
    assert tekrar.veri == ilk.veri
    assert len(sistem.odemeler(no).veri) == 1
