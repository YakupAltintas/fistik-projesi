"""M-03 Fiyat Defteri.

Gizlediği karar: fiyatın nasıl saklandığı ve belirli bir an için hangi fiyatın
geçerli olduğu.
  * Her giriş üç sınıfın fiyatını birlikte içerir (V-02); aynı gün yeniden
    giriş yeni bir SÜRÜMDÜR, eskisi silinmez.
  * Bir sürümün geçerlilik başlangıcı, giriş anındaki saattir.
  * Bir an için geçerli fiyat: o anın gününe ait, başlangıcı o andan önce ya da
    o anla AYNI olan en son sürüm. VARSAYIM (AC-09, B-02 açık): fiyatın
    değiştiği saniyede (14:00:00) yeni fiyat geçerlidir.
Sözleşme: S-03.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from . import hatalar, para, takvim
from .kalite import KaliteSinifi
from .portlar import IsBirimi


@dataclass
class FiyatSurumu:
    no: int
    tarih: date
    fiyatlar: dict[KaliteSinifi, Decimal]
    gecerlilik_baslangici: datetime


def tarih_dogrula(metin: object) -> date:
    t = takvim.tarih_coz(metin)
    if t is None:
        raise hatalar.gecersiz(hatalar.GECERSIZ_TARIH, "tarih YYYY-AA-GG biçiminde olmalı")
    return t


def _fiyat_coz(deger: object) -> Decimal:
    d = para.ondalik_coz(deger)
    if d is None or d <= para.SIFIR or not para.basamak_uygun(d, para.KURUS):
        raise hatalar.gecersiz(hatalar.GECERSIZ_FIYAT,
                               "fiyat 0'dan büyük ve en fazla 2 ondalık basamaklı olmalı")
    return para.kurusa_yuvarla(d)  # basamak uygun: yalnızca gösterimi sabitler


def fiyatlari_dogrula(ham: dict[str, object]) -> dict[KaliteSinifi, Decimal]:
    """Önce eksik sınıf (EKSIK_SINIF_FIYATI), sonra değer (GECERSIZ_FIYAT).

    VARSAYIM: Bilinmeyen anahtarlar (ör. 'RET') yok sayılır.
    """
    for s in KaliteSinifi:
        v = ham.get(s.value)
        if v is None or (isinstance(v, str) and not v.strip()):
            raise hatalar.gecersiz(hatalar.EKSIK_SINIF_FIYATI, f"{s.value} fiyatı eksik")
    return {s: _fiyat_coz(ham[s.value]) for s in KaliteSinifi}


def fiyatlari_gir(ib: IsBirimi, tarih: object, ham: dict[str, object], an: datetime) -> FiyatSurumu:
    """S-03 (fiyat kısmı): yeni sürüm kaydeder. Teslimatlara bağlamak M-02'nin işidir."""
    gun = tarih_dogrula(tarih)
    fiyatlar = fiyatlari_dogrula(ham)
    no = ib.fiyat_surumu_ekle(gun, fiyatlar, an)
    return FiyatSurumu(no, gun, fiyatlar, an)


def gecerli_fiyatlar(ib: IsBirimi, an: datetime) -> dict[KaliteSinifi, Decimal] | None:
    """O anın gününde, o an geçerli olan fiyatlar; yoksa None (V-03)."""
    an_anahtari = takvim.siralama_anahtari(an)
    gecerli = None
    for s in ib.fiyat_surumleri(takvim.gunu(an)):
        if takvim.siralama_anahtari(s.gecerlilik_baslangici) <= an_anahtari:
            gecerli = s  # liste artan sırada: son uyan en günceldir
    return dict(gecerli.fiyatlar) if gecerli else None


def gunun_son_surumu(ib: IsBirimi, tarih: object) -> FiyatSurumu:
    """GET /fiyatlar/{tarih}: o gün en son giriş yapılan sürüm.

    VARSAYIM: Sorgu "şu an geçerli olanı" değil, o günün en son sürümünü döner.
    """
    gun = tarih_dogrula(tarih)
    surumler = ib.fiyat_surumleri(gun)
    if not surumler:
        raise hatalar.bulunamadi(hatalar.FIYAT_BULUNAMADI, "bu gün için fiyat yok")
    return surumler[-1]
