"""Merkezin dış dünyadan beklediklerini tanımlayan portlar (ADR-001, 11 §2).

Portları merkez tanımlar; kenardaki bağdaştırıcılar gerçekleştirir:
  * Saat  -> K-05 (sistem saati / test modunda ayarlanabilir saat)
  * Depo  -> K-04 (SQLite)

Depo, bir "iş birimi" (tek veritabanı işlemi) açar. Bir kullanım durumunun
bütün okuma ve yazmaları aynı iş biriminde yapılır; iş birimi ya bütünüyle
kaydedilir ya da hiç kaydedilmez (ya hep ya hiç, H6-S19). Yazan iş birimleri
birbirini dışlar (ADR-004: ödemenin bölünmezliği).
"""
from __future__ import annotations

from contextlib import AbstractContextManager
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:  # yalnızca tip ipuçları için; çalışma anında döngü yok
    from .alici import Alici
    from .avans import Avans
    from .fiyat import FiyatSurumu
    from .kalite import KaliteSinifi
    from .odeme import Odeme
    from .satis import Satis
    from .teslimat import Duzeltme, Teslimat
    from .uretici import Uretici


class BenzersizlikIhlali(Exception):
    """Depo, bir benzersizlik kısıtı ihlal edilince bunu fırlatır
    (ör. aynı TC ile ikinci üretici, aynı teslimat için ikinci ödeme)."""


class Saat(Protocol):
    def simdi(self) -> datetime:
        """Şu anki an (saat dilimi bilgisiyle)."""


class IsBirimi(Protocol):
    # --- M-01 Üretici ---------------------------------------------------
    def uretici_ekle(self, tc: str, ad: str, telefon: str, kayit_zamani: datetime) -> int: ...
    def uretici_tc_ile(self, tc: str) -> Uretici | None: ...
    def uretici_no_ile(self, uretici_no: int) -> Uretici | None: ...

    # --- M-03 Fiyat -----------------------------------------------------
    def fiyat_surumu_ekle(self, tarih: date, fiyatlar: dict[KaliteSinifi, Decimal],
                          gecerlilik_baslangici: datetime) -> int: ...
    def fiyat_surumleri(self, tarih: date) -> list[FiyatSurumu]:
        """O günün sürümleri, (geçerlilik başlangıcı, giriş sırası) artan."""

    # --- M-02 Teslimat --------------------------------------------------
    def teslimat_ekle(self, t: Teslimat) -> int: ...
    def teslimat_getir(self, teslimat_no: int) -> Teslimat | None: ...
    def teslimat_guncelle(self, t: Teslimat) -> None: ...
    def teslimatlar_uretici(self, uretici_no: int, gun: date | None) -> list[Teslimat]:
        """Tartım zamanına göre artan; eşitlikte teslimat no'ya göre artan."""
    def fiyatsiz_teslimatlar(self, gun: date) -> list[Teslimat]: ...
    def duzeltme_ekle(self, d: Duzeltme) -> None: ...
    def duzeltmeler(self, teslimat_no: int) -> list[Duzeltme]: ...

    # --- M-08 Stok ------------------------------------------------------
    def stok_oku(self) -> dict[KaliteSinifi, Decimal]: ...
    def stok_yaz(self, sinif: KaliteSinifi, kg: Decimal) -> None: ...

    # --- M-06 Avans -----------------------------------------------------
    def avans_ekle(self, a: Avans) -> int: ...
    def avans_istek_ile(self, uretici_no: int, istek_kimligi: str) -> Avans | None: ...
    def acik_avanslar(self, uretici_no: int) -> list[Avans]:
        """Kalanı > 0 olan avanslar, veriliş sırasına göre (eskiden yeniye)."""
    def avans_guncelle(self, a: Avans) -> None: ...

    # --- M-07 Ödeme -----------------------------------------------------
    def odeme_ekle(self, o: Odeme) -> int: ...
    def odemeler(self, teslimat_no: int) -> list[Odeme]: ...

    # --- M-14 Alıcı -----------------------------------------------------
    def alici_ekle(self, ad: str, anahtar: str, telefon: str, kayit_zamani: datetime) -> int:
        """Aynı anahtarla ikinci kayıt BenzersizlikIhlali verir (INV-13)."""
    def alici_no_ile(self, alici_no: int) -> Alici | None: ...

    # --- M-13 Satış -----------------------------------------------------
    def satis_ekle(self, s: Satis) -> int: ...
    def satis_istek_ile(self, istek_kimligi: str) -> Satis | None: ...

    # --- M-09 Raporlama: yalnızca okuma ---------------------------------
    # Raporlama tabloları kendisi okumaz (docs/10 §3); kayıtları bu portlardan
    # alır, süzme ve toplama kurallarını ilgili modüllere sorar.
    def ureticiler(self) -> list[Uretici]:
        """Kayıt sırasına göre (no artan)."""
    def tum_teslimatlar(self) -> list[Teslimat]:
        """Tartım zamanına göre artan; eşitlikte teslimat no'ya göre artan."""
    def tum_avanslar(self) -> list[Avans]:
        """Veriliş sırasına göre (no artan), kapanmışlar dahil."""
    def tum_odemeler(self) -> list[Odeme]:
        """Ödeme sırasına göre (no artan)."""
    def alicilar(self) -> list[Alici]:
        """Kayıt sırasına göre (no artan)."""
    def tum_satislar(self) -> list[Satis]:
        """Satış sırasına göre (no artan)."""
    def tum_fiyat_surumleri(self) -> list[FiyatSurumu]:
        """(tarih, geçerlilik başlangıcı, no) artan."""

    # --- Test kancası ---------------------------------------------------
    def hepsini_sil(self) -> None: ...


class Depo(Protocol):
    def islem(self, yazma: bool = True) -> AbstractContextManager[IsBirimi]:
        """Bir iş birimi açar. yazma=True ise diğer yazan iş birimlerini dışlar."""
