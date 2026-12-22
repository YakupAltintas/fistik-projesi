"""Merkezin dışarıya bildirdiği iş hataları.

Merkez HTTP bilmez: her hata bir KOD ve bir TÜR taşır; türün HTTP koduna
çevrilmesi K-01 API'nin işidir (422 / 404 / 409).
"""
from __future__ import annotations

from enum import Enum


class HataTuru(Enum):
    GECERSIZ_GIRDI = "GECERSIZ_GIRDI"   # API: 422
    BULUNAMADI = "BULUNAMADI"           # API: 404
    CAKISMA = "CAKISMA"                 # API: 409 (duruma aykırı ya da çakışma)


class IsHatasi(Exception):
    def __init__(self, kod: str, tur: HataTuru, mesaj: str = ""):
        super().__init__(f"{kod}: {mesaj}")
        self.kod = kod
        self.tur = tur
        self.mesaj = mesaj or kod


def gecersiz(kod: str, mesaj: str = "") -> IsHatasi:
    return IsHatasi(kod, HataTuru.GECERSIZ_GIRDI, mesaj)


def bulunamadi(kod: str, mesaj: str = "") -> IsHatasi:
    return IsHatasi(kod, HataTuru.BULUNAMADI, mesaj)


def cakisma(kod: str, mesaj: str = "") -> IsHatasi:
    return IsHatasi(kod, HataTuru.CAKISMA, mesaj)


# --- Hata kodları (arayüz sözleşmesi taslağı, docs/12 §4) -------------------
GECERSIZ_TC = "GECERSIZ_TC"
ZORUNLU_ALAN_EKSIK = "ZORUNLU_ALAN_EKSIK"
GECERSIZ_AGIRLIK = "GECERSIZ_AGIRLIK"
GECERSIZ_FIYAT = "GECERSIZ_FIYAT"
EKSIK_SINIF_FIYATI = "EKSIK_SINIF_FIYATI"
GECERSIZ_TUTAR = "GECERSIZ_TUTAR"
AVANS_SINIRI_ASILDI = "AVANS_SINIRI_ASILDI"
URETICI_ZATEN_KAYITLI = "URETICI_ZATEN_KAYITLI"
URETICI_BULUNAMADI = "URETICI_BULUNAMADI"
TESLIMAT_BULUNAMADI = "TESLIMAT_BULUNAMADI"
FIYAT_BULUNAMADI = "FIYAT_BULUNAMADI"
GECERSIZ_DURUM = "GECERSIZ_DURUM"
ZATEN_ODENDI = "ZATEN_ODENDI"
DEGER_HESAPLANMADI = "DEGER_HESAPLANMADI"
ALICI_BULUNAMADI = "ALICI_BULUNAMADI"
ALICI_ZATEN_KAYITLI = "ALICI_ZATEN_KAYITLI"            # INV-13
STOK_YETERSIZ = "STOK_YETERSIZ"                        # INV-12 (satış ya da tartım düzeltme)
ISTEK_KIMLIGI_KULLANILDI = "ISTEK_KIMLIGI_KULLANILDI"  # aynı kimlik, farklı satış bilgileri (S-08)
# VARSAYIM: Sözleşme taslağında karşılığı olmayan iki girdi hatası için eklendi.
GECERSIZ_SINIF = "GECERSIZ_SINIF"   # sınıf BIRINCI/IKINCI/UCUNCU/RET dışında
GECERSIZ_TARIH = "GECERSIZ_TARIH"   # tarih YYYY-AA-GG biçiminde değil
