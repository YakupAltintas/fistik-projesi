"""Kullanım durumları (giriş portu, 11 §2): dış dünyanın merkeze yaptırabileceği işlemler.

Her kullanım durumu Depo'dan TEK bir iş birimi açar ve ilgili modülleri o iş
biriminin içinde çağırır; "şu an"ı Saat portundan alır. İş kuralı burada
değil, modüllerdedir; burası yalnızca işlem sınırını ve sırayı belirler.
"""
from __future__ import annotations

from decimal import Decimal

from . import avans, fiyat, odeme, stok, teslimat, uretici
from .fiyat import FiyatSurumu
from .kalite import KaliteSinifi
from .odeme import Odeme
from .portlar import Depo, Saat
from .teslimat import Duzeltme, Teslimat
from .uretici import Uretici

# VARSAYIM: Yetki (M-10) ve kimlik bilgisi sözleşmede yok; düzeltmeyi yapan
# kişi istekte belirtilmezse iz kaydına bu değer yazılır.
BILINMEYEN_KULLANICI = "bilinmiyor"


class FistikSistemi:
    def __init__(self, depo: Depo, saat: Saat):
        self.depo = depo
        self.saat = saat

    # --- UC-01 Üretici ------------------------------------------------------
    def uretici_kaydet(self, tc: object, ad: object, telefon: object) -> Uretici:
        with self.depo.islem() as ib:
            return uretici.kaydet(ib, tc, ad, telefon, self.saat.simdi())

    def uretici_sorgula(self, tc: object) -> tuple[Uretici, Decimal]:
        with self.depo.islem(yazma=False) as ib:
            u = uretici.bul_tc(ib, tc)
            return u, avans.acik_avans(ib, u.no)

    def uretici_teslimatlari(self, uretici_no: int | None,
                             tarih: object | None) -> list[tuple[Teslimat, list[Duzeltme]]]:
        with self.depo.islem(yazma=False) as ib:
            return [(t, teslimat.gecmis(ib, t.no))
                    for t in teslimat.uretici_teslimatlari(ib, uretici_no, tarih)]

    # --- UC-02 Tartım ---------------------------------------------------------
    def teslimat_tart(self, tc: object, brut: object, dara: object) -> Teslimat:
        with self.depo.islem() as ib:
            return teslimat.tart(ib, tc, brut, dara, self.saat.simdi())

    def teslimat_sorgula(self, teslimat_no: int | None) -> tuple[Teslimat, list[Duzeltme]]:
        with self.depo.islem(yazma=False) as ib:
            t = teslimat.sorgula(ib, teslimat_no)
            return t, teslimat.gecmis(ib, t.no)

    # --- UC-03 Günlük fiyat ---------------------------------------------------
    def fiyat_gir(self, tarih: object, ham: dict[str, object]) -> FiyatSurumu:
        """Sürüm kaydı ve fiyatsız teslimatlara bağlama AYNI iş biriminde."""
        with self.depo.islem() as ib:
            surum = fiyat.fiyatlari_gir(ib, tarih, ham, self.saat.simdi())
            teslimat.fiyat_bagla(ib, surum)
            return surum

    def fiyat_getir(self, tarih: object) -> FiyatSurumu:
        with self.depo.islem(yazma=False) as ib:
            return fiyat.gunun_son_surumu(ib, tarih)

    # --- UC-04 Kalite ---------------------------------------------------------
    def sinif_ver(self, teslimat_no: int | None, sinif: object) -> Teslimat:
        with self.depo.islem() as ib:
            return teslimat.sinif_ver(ib, teslimat_no, sinif)

    # --- UC-07 Düzeltme -------------------------------------------------------
    def tartim_duzelt(self, teslimat_no: int | None, brut: object, dara: object,
                      gerekce: object, kullanici: object = None) -> Teslimat:
        kisi = kullanici.strip() if isinstance(kullanici, str) and kullanici.strip() else BILINMEYEN_KULLANICI
        with self.depo.islem() as ib:
            return teslimat.tartimi_duzelt(ib, teslimat_no, brut, dara, gerekce, kisi,
                                           self.saat.simdi())

    # --- UC-05 Avans ----------------------------------------------------------
    def avans_ver(self, uretici_no: int | None, tutar: object, istek_kimligi: object) -> Decimal:
        with self.depo.islem() as ib:
            return avans.avans_ver(ib, uretici_no, tutar, istek_kimligi, self.saat.simdi())

    # --- UC-06 Ödeme ----------------------------------------------------------
    def odeme_yap(self, teslimat_no: int | None, istek_kimligi: object) -> Odeme:
        with self.depo.islem() as ib:  # yazan iş birimi: diğer yazanları dışlar (ADR-004)
            return odeme.odeme_yap(ib, teslimat_no, istek_kimligi, self.saat.simdi())

    def odemeler(self, teslimat_no: int | None) -> list[Odeme]:
        with self.depo.islem(yazma=False) as ib:
            return odeme.odemeler(ib, teslimat_no)

    # --- Stok -----------------------------------------------------------------
    def stok(self) -> dict[KaliteSinifi, Decimal]:
        with self.depo.islem(yazma=False) as ib:
            return stok.stok(ib)

    # --- Test kancası ---------------------------------------------------------
    def sifirla(self) -> None:
        with self.depo.islem() as ib:
            ib.hepsini_sil()
