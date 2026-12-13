"""M-08 Stok.

Gizlediği karar: stokun hangi kırılımda tutulduğu (şimdilik kalite sınıfı
bazında kg, V-17). Stok çıkışı kapsam dışı (B-31).
`ekle` / `cikar` YALNIZCA M-02 Teslimat tarafından, teslimatı değiştiren
işlemin içinde çağrılır (ADR-007) — INV-07 tek yerde korunur.
"""
from __future__ import annotations

from decimal import Decimal

from . import para
from .kalite import KaliteSinifi
from .portlar import IsBirimi


def ekle(ib: IsBirimi, sinif: KaliteSinifi, kg: Decimal) -> None:
    mevcut = ib.stok_oku()
    ib.stok_yaz(sinif, para.topla(mevcut.get(sinif, para.SIFIR), kg))


def cikar(ib: IsBirimi, sinif: KaliteSinifi, kg: Decimal) -> None:
    mevcut = ib.stok_oku()
    ib.stok_yaz(sinif, para.cikar(mevcut.get(sinif, para.SIFIR), kg))


def stok(ib: IsBirimi) -> dict[KaliteSinifi, Decimal]:
    mevcut = ib.stok_oku()
    return {s: mevcut.get(s, para.SIFIR) for s in KaliteSinifi}


def toplam(durum: dict[KaliteSinifi, Decimal]) -> Decimal:
    t = para.SIFIR
    for kg in durum.values():
        t = para.topla(t, kg)
    return t
