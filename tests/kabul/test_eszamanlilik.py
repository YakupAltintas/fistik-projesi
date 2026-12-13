"""Eşzamanlılıkta bozulabilen değişmezler (docs/09 tablosunda "Evet" olanlar).

INV-02 (çift ödeme) AC-25'te sınanıyor. Burada:
  INV-10 — aynı TC ile eşzamanlı kayıtlar
  INV-04 — aynı üreticiye eşzamanlı avanslar (sınır 50.000,00)
Eşzamanlılık hataları her koşuda görünmez; bu yüzden her test birkaç kez tekrarlanır
(H5-S12). Kaynak: docs/16-gelistirme-gunlugu.md §5 madde 1.
"""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

import kurulum as k

ES_ZAMANLI = 8


def _ayni_anda(islem, adet=ES_ZAMANLI):
    with ThreadPoolExecutor(max_workers=adet) as havuz:
        return list(havuz.map(lambda i: islem(i), range(adet)))


@pytest.mark.parametrize("tekrar", range(5))
def test_inv10_eszamanli_ayni_tc_kaydi(sistem, tekrar):
    tc = k.yeni_tc()
    sonuclar = _ayni_anda(lambda i: sistem.uretici_kaydet(tc, f"Üretici {i}", "05320000000"))

    basarili = [r for r in sonuclar if r.basarili]
    reddedilen = [r for r in sonuclar if not r.basarili]
    assert len(basarili) == 1
    assert all(r.hata == "URETICI_ZATEN_KAYITLI" for r in reddedilen)
    # Kayıtlı olan, kabul edilen isteğin üreticisidir
    sorgu = sistem.uretici_getir(tc)
    assert sorgu.basarili and sorgu.veri["ureticiNo"] == basarili[0].veri["ureticiNo"]


@pytest.mark.parametrize("tekrar", range(5))
def test_inv04_eszamanli_avanslar_siniri_asmaz(sistem, tekrar):
    """0,00 açık avansa aynı anda 8 × 10.000,00: tam 5'i kabul, açık avans 50.000,00."""
    u = k.kayitli_uretici(sistem)
    sonuclar = _ayni_anda(lambda i: sistem.avans_ver(u["no"], "10000.00", k.istek_kimligi()))

    kabul = [r for r in sonuclar if r.basarili]
    red = [r for r in sonuclar if not r.basarili]
    assert len(kabul) == 5
    assert all(r.hata == "AVANS_SINIRI_ASILDI" for r in red)
    assert k.acik_avans(sistem, u) == "50000.00"


@pytest.mark.parametrize("tekrar", range(3))
def test_inv05_eszamanli_odeme_ve_avans(sistem, tekrar):
    """Ödeme (mahsup) ile yeni avans aynı anda: avans korunumu bozulmaz.

    Başlangıç: açık avans 10.000,00; teslimat değeri 200.000,00 (hak ediş 196.000,00).
    Sıra ne olursa olsun:
      - ödeme önce: düşülen 10.000,00, sonra +5.000,00 → açık 5.000,00
      - avans önce: açık 15.000,00, düşülen 15.000,00 → açık 0,00
    Her iki durumda: verilen toplam (15.000,00) = açık avans + düşülen.
    """
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    no = k.siniflandirilmis_teslimat(sistem, u, "500.0", "BIRINCI")
    k.avans_ver(sistem, u, "10000.00")

    def islem(i):
        if i == 0:
            return sistem.odeme_yap(no, k.istek_kimligi())
        return sistem.avans_ver(u["no"], "5000.00", k.istek_kimligi())

    odeme, avans = _ayni_anda(islem, adet=2)

    assert odeme.basarili and avans.basarili
    acik = Decimal(k.acik_avans(sistem, u))
    dusulen = Decimal(odeme.veri["dusulenAvans"])
    assert acik + dusulen == Decimal("15000.00")
    assert (acik, dusulen) in {(Decimal("5000.00"), Decimal("10000.00")),
                               (Decimal("0.00"), Decimal("15000.00"))}
