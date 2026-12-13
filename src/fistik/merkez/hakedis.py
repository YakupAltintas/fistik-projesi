"""M-05 Hak Ediş Kuralları.

Gizlediği karar: teslimat değerinden ödenecek tutara giden formül — kesintiler,
sıraları ve yuvarlamanın hangi kalemde yapıldığı.
  * değer    = yuvarla(net kg × birim fiyat)              (V-09, INV-11)
  * kesinti  = yuvarla(değer × %2)                        (V-10)
  * hak ediş = değer − kesinti                            (V-12)
Her kalem ayrı ayrı kuruşa, yarım yukarı yuvarlanır (ADR-006, B-37 açık).
Avans mahsubu M-06'nın, sıranın bölünmez uygulanması M-07'nin kararıdır.
"""
from __future__ import annotations

from decimal import Decimal

from . import para

KESINTI_ORANI = Decimal("0.02")  # V-10 (yalnızca biçim örneği; B-20 açık)


def teslimat_degeri(net_kg: Decimal, birim_fiyat: Decimal) -> Decimal:
    """10.1 × 300.45 = 3034.545 -> 3034.55"""
    return para.kurusa_yuvarla(para.carp(net_kg, birim_fiyat))


def hak_edis(deger: Decimal) -> tuple[Decimal, Decimal]:
    """değer -> (kesinti, hak ediş). 3034.55 -> (60.69, 2973.86)"""
    kesinti = para.kurusa_yuvarla(para.carp(deger, KESINTI_ORANI))
    return kesinti, para.cikar(deger, kesinti)
