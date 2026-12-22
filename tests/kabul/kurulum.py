"""Test verisini hazırlayan yardımcılar: kabul kriterlerindeki "Verilen" adımları.

Her yardımcı hazırlık adımının BAŞARILI olduğunu da denetler; hazırlık
başarısızsa test "yanlış nedenle" geçmesin diye hemen durur.
"""
from __future__ import annotations

import itertools
import uuid

from conftest import ORNEK_FIYATLAR

_sayac = itertools.count(1)


def yeni_tc() -> str:
    """Her çağrıda farklı, 11 haneli bir TC üretir (biçim denetimi B-27 açık)."""
    return f"{10000000000 + next(_sayac):011d}"


def istek_kimligi() -> str:
    return str(uuid.uuid4())


def kayitli_uretici(s, ad: str = "Ahmet Yılmaz", tc: str | None = None) -> dict:
    tc = tc or yeni_tc()
    r = s.uretici_kaydet(tc, ad, "05321234567")
    assert r.basarili, f"Hazırlık başarısız: üretici kaydı ({r.hata})"
    return {"tc": tc, "no": r.veri["ureticiNo"], "ad": ad}


def fiyatlari_gir(s, fiyatlar: dict | None = None) -> None:
    r = s.fiyat_gir(s.gun, fiyatlar or ORNEK_FIYATLAR)
    assert r.basarili, f"Hazırlık başarısız: fiyat girişi ({r.hata})"


def tartilmis_teslimat(s, uretici: dict, brut: str, dara: str = "0.0") -> str:
    r = s.teslimat_tart(uretici["tc"], brut, dara)
    assert r.basarili, f"Hazırlık başarısız: tartım ({r.hata})"
    return r.veri["teslimatNo"]


def siniflandirilmis_teslimat(s, uretici: dict, net: str, sinif: str) -> str:
    no = tartilmis_teslimat(s, uretici, net, "0.0")
    r = s.sinif_ver(no, sinif)
    assert r.basarili, f"Hazırlık başarısız: sınıflandırma ({r.hata})"
    return no


def odenmis_teslimat(s, uretici: dict, net: str = "500.0", sinif: str = "BIRINCI") -> str:
    no = siniflandirilmis_teslimat(s, uretici, net, sinif)
    r = s.odeme_yap(no, istek_kimligi())
    assert r.basarili, f"Hazırlık başarısız: ödeme ({r.hata})"
    return no


def avans_ver(s, uretici: dict, tutar: str) -> None:
    r = s.avans_ver(uretici["no"], tutar, istek_kimligi())
    assert r.basarili, f"Hazırlık başarısız: avans ({r.hata})"


def acik_avans(s, uretici: dict) -> str:
    r = s.uretici_getir(uretici["tc"])
    assert r.basarili
    return r.veri["acikAvans"]


def stok(s, sinif: str = "TOPLAM") -> str:
    r = s.stok()
    assert r.basarili
    return r.veri[sinif]
