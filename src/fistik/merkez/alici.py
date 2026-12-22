"""M-14 Alıcı Kaydı.

Gizlediği karar: bir alıcıyı tanımlamak için hangi bilgilerin gerektiği (ad
zorunlu, telefon isteğe bağlı) ve iki kaydın aynı alıcı sayılıp sayılmadığı.
Sözleşme: S-09 · Değişmez: INV-13 (ad benzersiz).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from . import hatalar
from .portlar import BenzersizlikIhlali, IsBirimi


@dataclass(frozen=True)
class Alici:
    no: int
    ad: str
    telefon: str


def ad_anahtari(ad: str) -> str:
    """Aynı alıcı mı? Türkçe büyük/küçük harf ve fazla boşluk farkı sayılmaz (INV-13)."""
    return " ".join(ad.split()).replace("İ", "i").replace("I", "ı").lower()


def kaydet(ib: IsBirimi, ad: object, telefon: object, an: datetime) -> Alici:
    """S-09: yeni alıcı kaydı."""
    if not isinstance(ad, str) or not ad.strip():
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "alıcı adı zorunlu")
    ad = " ".join(ad.split())
    telefon = telefon.strip() if isinstance(telefon, str) else ""
    try:
        no = ib.alici_ekle(ad, ad_anahtari(ad), telefon, an)
    except BenzersizlikIhlali:
        raise hatalar.cakisma(hatalar.ALICI_ZATEN_KAYITLI, "bu adla kayıtlı alıcı var") from None
    return Alici(no, ad, telefon)


def bul_no(ib: IsBirimi, alici_no: int | None) -> Alici:
    a = ib.alici_no_ile(alici_no) if alici_no is not None else None
    if a is None:
        raise hatalar.bulunamadi(hatalar.ALICI_BULUNAMADI, "alıcı bulunamadı")
    return a
