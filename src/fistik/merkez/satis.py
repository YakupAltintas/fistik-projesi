"""M-13 Satış.

Gizlediği karar: depodan çıkışın nasıl kaydedildiği — bir satışta neyin
tutulduğu ve tekrar gelen isteğin nasıl tanındığı (V-20, ADR-009).
  * tutar = kg × birim fiyat, kuruşa yarım yukarı yuvarlanır.
  * Alıcı, M-14 Alıcı Kaydı'ndaki numarasıyla tutulur; ad satışa kopyalanmaz.
  * Stokun yetip yetmediğine M-08 Stok karar verir (INV-12).
  * Satış kesindir: iptal, iade ve tahsilat kapsam dışıdır (B-46).
Sözleşme: S-08.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal

from . import alici, hatalar, kalite, para, stok
from .kalite import KaliteSinifi
from .portlar import IsBirimi


@dataclass(frozen=True)
class Satis:
    no: int
    alici_no: int
    sinif: KaliteSinifi
    kg: Decimal
    birim_fiyat: Decimal
    tutar: Decimal
    istek_kimligi: str
    zaman: datetime


def _zorunlu(deger: object, ad: str) -> str:
    if not isinstance(deger, str) or not deger.strip():
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, f"{ad} zorunlu")
    return deger.strip()


def _pozitif(metin: str, adim: Decimal, kod: str, mesaj: str) -> Decimal:
    d = para.ondalik_coz(metin)
    if d is None or d <= para.SIFIR or not para.basamak_uygun(d, adim):
        raise hatalar.gecersiz(kod, mesaj)
    return d


def satis_yap(ib: IsBirimi, alici_no: int | None, sinif: object, kg: object, birim_fiyat: object,
              istek_kimligi: object, an: datetime) -> Satis:
    """S-08: satış kaydı ve stok düşümü aynı iş biriminde; ya ikisi ya hiçbiri."""
    a = alici.bul_no(ib, alici_no)
    karar = kalite.karar_coz(sinif)
    if not isinstance(karar, KaliteSinifi):
        raise hatalar.gecersiz(hatalar.GECERSIZ_SINIF, "reddedilen ürün satılamaz: depoda değildir")
    miktar = _pozitif(_zorunlu(kg, "kg"), para.ONDA_BIR_KG, hatalar.GECERSIZ_AGIRLIK,
                      "kg 0'dan büyük ve en fazla 0,1 kg hassasiyetinde olmalı")
    fiyat = _pozitif(_zorunlu(birim_fiyat, "birim fiyat"), para.KURUS, hatalar.GECERSIZ_FIYAT,
                     "fiyat 0'dan büyük ve en fazla 2 ondalık basamaklı olmalı")
    kimlik = _zorunlu(istek_kimligi, "istekKimligi")

    onceki = ib.satis_istek_ile(kimlik)
    if onceki is not None:
        if (onceki.alici_no, onceki.sinif, onceki.kg, onceki.birim_fiyat) != (a.no, karar, miktar, fiyat):
            raise hatalar.cakisma(hatalar.ISTEK_KIMLIGI_KULLANILDI,
                                  "bu istekle başka bilgilerle bir satış zaten kaydedildi")
        return onceki

    stok.cikar(ib, karar, miktar)
    s = Satis(0, a.no, karar, miktar, fiyat, para.kurusa_yuvarla(para.carp(miktar, fiyat)), kimlik, an)
    return replace(s, no=ib.satis_ekle(s))
