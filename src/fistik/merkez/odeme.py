"""M-07 Ödeme — derin işlem: ödemeYap (cephe, docs/10 §2).

Gizlediği karar: bir ödemenin bölünmez (ya hep ya hiç) biçimde nasıl
gerçekleştirildiği ve çift ödemenin nasıl engellendiği (ADR-004).

`odeme_yap` her zaman Depo'nun YAZAN (birbirini dışlayan) tek bir iş biriminin
içinde çağrılır. Oku → kontrol et → hesapla → avansı düş → ödeme kaydı →
durumu ODENDI yap adımlarının hepsi o iş biriminde yapılır; herhangi bir adım
hata verirse hiçbiri kalıcı olmaz. Son savunma: depoda teslimat başına tek
ödeme kaydına izin veren benzersizlik kısıtı (INV-02).
Sözleşme: S-06 · Değişmezler: INV-01 … INV-05, INV-08.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal

from . import avans, hakedis, hatalar, para, teslimat
from .portlar import BenzersizlikIhlali, IsBirimi


@dataclass(frozen=True)
class Odeme:
    no: int
    teslimat_no: int
    istek_kimligi: str
    deger: Decimal
    kesinti: Decimal
    hak_edis: Decimal
    dusulen_avans: Decimal
    odenecek: Decimal
    zaman: datetime


def odeme_yap(ib: IsBirimi, teslimat_no: int | None, istek_kimligi: object, an: datetime) -> Odeme:
    t = teslimat.sorgula(ib, teslimat_no)
    kimlik = avans.istek_kimligi_dogrula(istek_kimligi)

    # Aynı istek kimliğiyle tekrar: ilk cevap aynen döner (AC-19, docs/12 §5).
    for onceki in ib.odemeler(t.no):
        if onceki.istek_kimligi == kimlik:
            return onceki

    deger = teslimat.odemeye_hazir(t)                       # ZATEN_ODENDI / GECERSIZ_DURUM / DEGER_HESAPLANMADI
    kesinti, hak_edis = hakedis.hak_edis(deger)             # M-05
    dusulen = avans.mahsup_et(ib, t.uretici_no, hak_edis)   # M-06: min(açık avans, hak ediş)
    odenecek = para.cikar(hak_edis, dusulen)                # INV-03: ≥ 0

    o = Odeme(0, t.no, kimlik, deger, kesinti, hak_edis, dusulen, odenecek, an)
    try:
        no = ib.odeme_ekle(o)
    except BenzersizlikIhlali:
        raise hatalar.cakisma(hatalar.ZATEN_ODENDI, "teslimat zaten ödendi") from None
    teslimat.odendi_isaretle(ib, t)
    return replace(o, no=no)


def odemeler(ib: IsBirimi, teslimat_no: int | None) -> list[Odeme]:
    t = teslimat.sorgula(ib, teslimat_no)
    return ib.odemeler(t.no)
