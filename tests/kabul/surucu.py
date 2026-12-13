"""Sürücü katmanı: testler ile arayüz sözleşmesi arasındaki tek bağlantı noktası.

Testler iş dilinde yazılır ("üreticiyi kaydet", "öde"); sözleşmenin biçimi
(URL'ler, alan adları, HTTP kodları) yalnızca bu dosyada saklanır.

UYARI: Buradaki URL ve alan adları BİZİM TASLAĞIMIZDIR
(docs/12-c4-ve-arayuz.md §4). Hocanın arayüz sözleşmesi gelince yalnızca
bu dosya değişir; testler ve beklenen değerler değişmez.

Para ve ağırlık değerleri her zaman METİN olarak verilir ve alınır
("500.0", "186000.00"); böylece "500.05" gibi geçersiz girdiler de
gönderilebilir ve hiçbir değer float'a dönüşmez (ADR-006).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Optional

import httpx


@dataclass
class Sonuc:
    """Bir işlemin dışarıdan görülen sonucu."""

    basarili: bool
    veri: Any = None
    hata: Optional[str] = None  # yalnızca hata KODU; mesaj metnine asla bakılmaz
    http_kodu: int = 0
    ham: dict = field(default_factory=dict)


def para(metin: str) -> Decimal:
    return Decimal(metin)


class HttpSurucu:
    """Taslak arayüz sözleşmesini (HTTP/JSON) konuşan sürücü."""

    def __init__(self, taban_url: str, zaman_asimi: float = 10.0):
        self.istemci = httpx.Client(base_url=taban_url, timeout=zaman_asimi)

    # --- iç yardımcı ---------------------------------------------------
    def _cagir(self, yontem: str, yol: str, json: Any = None, params: Any = None) -> Sonuc:
        cevap = self.istemci.request(yontem, yol, json=json, params=params)
        try:
            govde = cevap.json()
        except ValueError:
            govde = None
        if 200 <= cevap.status_code < 300:
            return Sonuc(True, veri=govde, http_kodu=cevap.status_code)
        hata = govde.get("hata") if isinstance(govde, dict) else None
        return Sonuc(False, hata=hata, http_kodu=cevap.status_code,
                     ham=govde if isinstance(govde, dict) else {})

    # --- test kancaları (taslak; gerçek sözleşmede yoksa ilgili testler atlanır)
    def sifirla(self) -> bool:
        return self._cagir("POST", "/_test/sifirla").basarili

    def saat_ayarla(self, zaman_iso: str) -> bool:
        """zaman_iso: '2026-09-15T14:00:00+03:00'"""
        return self._cagir("PUT", "/_test/saat", json={"zaman": zaman_iso}).basarili

    # --- S-01 Üretici --------------------------------------------------
    def uretici_kaydet(self, tc: str, ad: str, telefon: str) -> Sonuc:
        return self._cagir("POST", "/ureticiler",
                           json={"tcKimlikNo": tc, "ad": ad, "telefon": telefon})

    def uretici_getir(self, tc: str) -> Sonuc:
        """veri: {ureticiNo, ad, telefon, acikAvans}"""
        return self._cagir("GET", "/ureticiler", params={"tc": tc})

    def uretici_teslimatlari(self, uretici_no: str, tarih: Optional[str] = None) -> Sonuc:
        params = {"tarih": tarih} if tarih else None
        return self._cagir("GET", f"/ureticiler/{uretici_no}/teslimatlar", params=params)

    # --- S-02 Teslimat -------------------------------------------------
    def teslimat_tart(self, tc: str, brut: str, dara: str) -> Sonuc:
        """veri: {teslimatNo, durum, netKg, birimFiyatlar}"""
        return self._cagir("POST", "/teslimatlar",
                           json={"tcKimlikNo": tc, "brutKg": brut, "daraKg": dara})

    def teslimat_getir(self, teslimat_no: str) -> Sonuc:
        """veri: {teslimatNo, durum, sinif, netKg, birimFiyatlar, deger, gecmis}"""
        return self._cagir("GET", f"/teslimatlar/{teslimat_no}")

    # --- S-03 Fiyat ----------------------------------------------------
    def fiyat_gir(self, tarih: str, fiyatlar: dict[str, str]) -> Sonuc:
        """fiyatlar: {"BIRINCI": "400.00", "IKINCI": "350.00", "UCUNCU": "300.00"}"""
        return self._cagir("PUT", f"/fiyatlar/{tarih}", json=fiyatlar)

    def fiyatlar_getir(self, tarih: str) -> Sonuc:
        return self._cagir("GET", f"/fiyatlar/{tarih}")

    # --- S-04 Kalite ---------------------------------------------------
    def sinif_ver(self, teslimat_no: str, sinif: str) -> Sonuc:
        """sinif: BIRINCI | IKINCI | UCUNCU | RET"""
        return self._cagir("POST", f"/teslimatlar/{teslimat_no}/siniflandirma",
                           json={"sinif": sinif})

    # --- S-07 Düzeltme -------------------------------------------------
    def tartim_duzelt(self, teslimat_no: str, brut: str, dara: str, gerekce: str) -> Sonuc:
        return self._cagir("POST", f"/teslimatlar/{teslimat_no}/duzeltme",
                           json={"brutKg": brut, "daraKg": dara, "gerekce": gerekce})

    # --- S-05 Avans ----------------------------------------------------
    def avans_ver(self, uretici_no: str, tutar: str, istek_kimligi: str) -> Sonuc:
        return self._cagir("POST", f"/ureticiler/{uretici_no}/avanslar",
                           json={"tutar": tutar, "istekKimligi": istek_kimligi})

    # --- S-06 Ödeme ----------------------------------------------------
    def odeme_yap(self, teslimat_no: str, istek_kimligi: str) -> Sonuc:
        """veri: {odemeNo, deger, kesinti, hakEdis, dusulenAvans, odenecek}"""
        return self._cagir("POST", f"/teslimatlar/{teslimat_no}/odeme",
                           json={"istekKimligi": istek_kimligi})

    def odemeler(self, teslimat_no: str) -> Sonuc:
        return self._cagir("GET", f"/teslimatlar/{teslimat_no}/odemeler")

    # --- Stok ----------------------------------------------------------
    def stok(self) -> Sonuc:
        """veri: {BIRINCI, IKINCI, UCUNCU, TOPLAM} (kg, metin)"""
        return self._cagir("GET", "/stok")
