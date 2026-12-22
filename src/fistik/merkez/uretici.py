"""M-01 Üretici Kaydı.

Gizlediği karar: bir üreticiyi tanımlamak için hangi bilgilerin zorunlu olduğu
ve kimliğin nasıl doğrulandığı (şimdilik: TC tam 11 rakam; resmî kontrol hanesi
algoritması uygulanmıyor — B-27 açık).
Sözleşme: S-01 · Değişmez: INV-10 (TC benzersiz).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

from . import hatalar
from .portlar import BenzersizlikIhlali, IsBirimi

_TC = re.compile(r"[0-9]{11}")


@dataclass
class Uretici:
    no: int
    tc: str
    ad: str
    telefon: str


def _bos_mu(deger: object) -> bool:
    return deger is None or not isinstance(deger, str) or not deger.strip()


def tc_dogrula(tc: object) -> str:
    """Boş -> ZORUNLU_ALAN_EKSIK; 11 rakam değilse -> GECERSIZ_TC."""
    if tc is None or (isinstance(tc, str) and not tc.strip()):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "TC kimlik no zorunlu")
    if not isinstance(tc, str) or not _TC.fullmatch(tc):
        raise hatalar.gecersiz(hatalar.GECERSIZ_TC, "TC kimlik no tam 11 rakam olmalı")
    return tc


def kaydet(ib: IsBirimi, tc: object, ad: object, telefon: object, an: datetime) -> Uretici:
    """S-01: yeni üretici kaydı."""
    tc = tc_dogrula(tc)
    if _bos_mu(ad):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "ad zorunlu")
    if _bos_mu(telefon):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "telefon zorunlu")
    ad = ad.strip()  # type: ignore[union-attr]
    telefon = telefon.strip()  # type: ignore[union-attr]
    if ib.uretici_tc_ile(tc) is not None:
        raise hatalar.cakisma(hatalar.URETICI_ZATEN_KAYITLI, "bu TC ile kayıtlı üretici var")
    try:
        no = ib.uretici_ekle(tc, ad, telefon, an)
    except BenzersizlikIhlali:
        raise hatalar.cakisma(hatalar.URETICI_ZATEN_KAYITLI, "bu TC ile kayıtlı üretici var") from None
    return Uretici(no, tc, ad, telefon)


def bul_tc(ib: IsBirimi, tc: object) -> Uretici:
    tc = tc_dogrula(tc)
    u = ib.uretici_tc_ile(tc)
    if u is None:
        raise hatalar.bulunamadi(hatalar.URETICI_BULUNAMADI, "üretici bulunamadı")
    return u


def bul_no(ib: IsBirimi, uretici_no: int | None) -> Uretici:
    u = ib.uretici_no_ile(uretici_no) if uretici_no is not None else None
    if u is None:
        raise hatalar.bulunamadi(hatalar.URETICI_BULUNAMADI, "üretici bulunamadı")
    return u
