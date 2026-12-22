"""M-08 Stok.

Gizlediği karar: stokun hangi kırılımda tutulduğu (şimdilik kalite sınıfı
bazında kg, V-17).
`ekle` / `cikar` YALNIZCA M-02 Teslimat (giriş, düzeltme) ve M-13 Satış (çıkış)
tarafından, kaydı değiştiren işlemin içinde çağrılır (ADR-007, ADR-009).
"Stok eksiye düşemez" (INV-12) burada, tek yerde korunur.
"""
from __future__ import annotations

from decimal import Decimal

from . import hatalar, para
from .kalite import KaliteSinifi
from .portlar import IsBirimi


def ekle(ib: IsBirimi, sinif: KaliteSinifi, kg: Decimal) -> None:
    mevcut = ib.stok_oku()
    ib.stok_yaz(sinif, para.topla(mevcut.get(sinif, para.SIFIR), kg))


def cikar(ib: IsBirimi, sinif: KaliteSinifi, kg: Decimal) -> None:
    mevcut = ib.stok_oku().get(sinif, para.SIFIR)
    if kg > mevcut:
        raise hatalar.cakisma(hatalar.STOK_YETERSIZ,
                              f"depoda bu sınıftan {para.agirlik_metni(mevcut)} kg var, "
                              f"{para.agirlik_metni(kg)} kg çıkarılamaz")
    ib.stok_yaz(sinif, para.cikar(mevcut, kg))


def stok(ib: IsBirimi) -> dict[KaliteSinifi, Decimal]:
    mevcut = ib.stok_oku()
    return {s: mevcut.get(s, para.SIFIR) for s in KaliteSinifi}


def toplam(durum: dict[KaliteSinifi, Decimal]) -> Decimal:
    t = para.SIFIR
    for kg in durum.values():
        t = para.topla(t, kg)
    return t
