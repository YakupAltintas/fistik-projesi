"""M-06 Avans Hesabı.

Gizlediği karar: avansın sınırı, nasıl tutulduğu ve ödemelerden hangi kurala
göre düşüldüğü.
  * Tutar > 0 ve kuruş hassasiyetinde; açık avans + tutar ≤ 50.000,00 (V-11, INV-04).
  * Aynı istek kimliğiyle gelen tekrar istek İLK CEVABI döner, yeni kayıt
    oluşmaz (S-05, AC-19). VARSAYIM: istek kimliğinin kapsamı üreticidir;
    yalnızca BAŞARILI cevaplar saklanır (reddedilen istek tekrar değerlendirilir).
  * Mahsup (yalnızca M-07 çağırır): en eski avanstan başlayarak (VARSAYIM: FIFO)
    en fazla verilen tutar kadar düşülür (DM-2: ACIK -> KISMEN_MAHSUP -> KAPANDI).
Değişmezler: INV-04, INV-05.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal
from enum import Enum

from . import hatalar, para, uretici
from .portlar import IsBirimi

AVANS_SINIRI = Decimal("50000.00")  # V-11 (B-17 açık)


class AvansDurumu(Enum):
    ACIK = "ACIK"
    KISMEN_MAHSUP = "KISMEN_MAHSUP"
    KAPANDI = "KAPANDI"


@dataclass(frozen=True)
class Avans:
    no: int
    uretici_no: int
    tutar: Decimal
    kalan: Decimal
    durum: AvansDurumu
    istek_kimligi: str
    zaman: datetime
    acik_avans_sonrasi: Decimal  # ilk cevapta dönen açık avans (tekrar isteğe aynen döner)


def istek_kimligi_dogrula(kimlik: object) -> str:
    if kimlik is None or not isinstance(kimlik, str) or not kimlik.strip():
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "istekKimligi zorunlu")
    return kimlik


def _tutar_coz(tutar: object) -> Decimal:
    if tutar is None or (isinstance(tutar, str) and not tutar.strip()):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "tutar zorunlu")
    d = para.ondalik_coz(tutar)
    if d is None or d <= para.SIFIR or not para.basamak_uygun(d, para.KURUS):
        raise hatalar.gecersiz(hatalar.GECERSIZ_TUTAR,
                               "tutar 0'dan büyük ve en fazla 2 ondalık basamaklı olmalı")
    return para.kurusa_yuvarla(d)


def acik_avans(ib: IsBirimi, uretici_no: int) -> Decimal:
    toplam = para.SIFIR
    for a in ib.acik_avanslar(uretici_no):
        toplam = para.topla(toplam, a.kalan)
    return toplam


def avans_ver(ib: IsBirimi, uretici_no: int | None, tutar: object, istek_kimligi: object,
              an: datetime) -> Decimal:
    """S-05. Dönen değer: işlemden sonraki açık avans."""
    u = uretici.bul_no(ib, uretici_no)
    kimlik = istek_kimligi_dogrula(istek_kimligi)
    miktar = _tutar_coz(tutar)
    onceki = ib.avans_istek_ile(u.no, kimlik)
    if onceki is not None:
        return onceki.acik_avans_sonrasi
    acik = acik_avans(ib, u.no)
    yeni_acik = para.topla(acik, miktar)
    if yeni_acik > AVANS_SINIRI:
        raise hatalar.cakisma(hatalar.AVANS_SINIRI_ASILDI,
                              f"açık avans {para.para_metni(AVANS_SINIRI)} TL'yi aşamaz")
    ib.avans_ekle(Avans(0, u.no, miktar, miktar, AvansDurumu.ACIK, kimlik, an, yeni_acik))
    return yeni_acik


def _durum(a: Avans, kalan: Decimal) -> AvansDurumu:
    if kalan == para.SIFIR:
        return AvansDurumu.KAPANDI
    if kalan < a.tutar:
        return AvansDurumu.KISMEN_MAHSUP
    return AvansDurumu.ACIK


def mahsup_et(ib: IsBirimi, uretici_no: int, en_fazla: Decimal) -> Decimal:
    """YALNIZCA M-07 çağırır. düşülen = min(açık avans, en_fazla) (V-12)."""
    kalan_hak = en_fazla
    dusulen = para.SIFIR
    for a in ib.acik_avanslar(uretici_no):
        if kalan_hak <= para.SIFIR:
            break
        pay = min(a.kalan, kalan_hak)
        yeni_kalan = para.cikar(a.kalan, pay)
        ib.avans_guncelle(replace(a, kalan=yeni_kalan, durum=_durum(a, yeni_kalan)))
        kalan_hak = para.cikar(kalan_hak, pay)
        dusulen = para.topla(dusulen, pay)
    return dusulen
