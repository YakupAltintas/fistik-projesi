"""M-09 Raporlama.

Gizlediği karar: raporların içeriği ve biçimi (docs/10). Kendisi kural uygulamaz,
diğer modüllere SORAR (docs/10 §3, UC-08, H7-S10/S12):
  * kayıtları depodan yalnızca okuma portlarıyla alır, hiçbir şey yazmaz;
  * "alınan ürün mü", "sınıf / fiyat / ödeme bekliyor mu" sorularını M-02 Teslimat'a,
  * açık avansı M-06 Avans'a, stok miktarını M-08 Stok'a,
  * bir anın hangi güne düştüğünü M-11 Takvim'e sorar;
  * kesinti, hak ediş ve düşülen avans YENİDEN HESAPLANMAZ: ödeme kayıtlarından toplanır.
Böylece kesinti oranı ya da "gün" tanımı değişirse rapor kendiliğinden doğru kalır
(docs/10 §4: reddedilen A-4 seçeneğinin tehlikesi).

Bedeli (bilinen ödünleşim): bütün kayıtlar okunup bellekte süzülür. Bir alım merkezinin
bir sezonluk verisi için yeterli; büyürse depo portlarına aralık sorgusu eklenir,
bu modülün dışarıya verdiği söz değişmez.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

from . import alici, avans, fiyat, kalite, para, stok, takvim, teslimat, uretici
from .alici import Alici
from .avans import Avans
from .fiyat import FiyatSurumu
from .kalite import KaliteSinifi
from .odeme import Odeme
from .portlar import IsBirimi
from .satis import Satis
from .teslimat import Teslimat
from .uretici import Uretici

SIFIR = para.SIFIR
EN_UZUN_DONEM_GUN = 400  # günlük döküm satırı sınırı


# --- Rapor yapıları ------------------------------------------------------------------
@dataclass(frozen=True)
class Toplam:
    adet: int = 0
    kg: Decimal = SIFIR


@dataclass(frozen=True)
class SinifToplami:
    adet: int = 0
    kg: Decimal = SIFIR
    deger: Decimal = SIFIR


@dataclass(frozen=True)
class OdemeToplami:
    adet: int = 0
    deger: Decimal = SIFIR
    kesinti: Decimal = SIFIR
    hak_edis: Decimal = SIFIR
    dusulen_avans: Decimal = SIFIR
    odenecek: Decimal = SIFIR


@dataclass(frozen=True)
class SatisToplami:
    adet: int = 0
    kg: Decimal = SIFIR
    tutar: Decimal = SIFIR


@dataclass(frozen=True)
class GunlukAlim:
    gun: date
    teslimat_sayisi: int
    alinan_kg: Decimal
    odenen: Decimal


@dataclass(frozen=True)
class UreticiHareketi:
    uretici: Uretici
    teslimat_sayisi: int
    alinan_kg: Decimal
    odenen: Decimal


@dataclass(frozen=True)
class DonemRaporu:
    bas: date
    bit: date
    teslimat_sayisi: int
    alinan_kg: Decimal
    reddedilen: Toplam
    sinif_bekleyen: Toplam
    siniflar: dict[KaliteSinifi, SinifToplami]
    odeme: OdemeToplami
    avans_adet: int
    avans_tutar: Decimal
    gunluk: list[GunlukAlim]
    ureticiler: list[UreticiHareketi]
    satis: SatisToplami


@dataclass(frozen=True)
class GunOzeti:
    gun: date
    teslimat_sayisi: int
    alinan_kg: Decimal
    odeme_sayisi: int
    odenen: Decimal
    sinif_bekleyen: int
    fiyat_bekleyen: int
    odeme_bekleyen: int
    odeme_bekleyen_deger: Decimal
    acik_avans_toplami: Decimal
    uretici_sayisi: int
    son_teslimatlar: list[Teslimat] = field(default_factory=list)


@dataclass(frozen=True)
class UreticiOzeti:
    uretici: Uretici
    teslimat_sayisi: int
    alinan_kg: Decimal
    acik_avans: Decimal
    odenen: Decimal


@dataclass(frozen=True)
class UreticiDokumu:
    uretici: Uretici
    teslimatlar: list[Teslimat]
    avanslar: list[Avans]
    odemeler: list[Odeme]
    acik_avans: Decimal
    alinan_kg: Decimal
    odenen: Decimal


@dataclass(frozen=True)
class StokSatiri:
    kg: Decimal           # şu an depoda olan: giren − satılan (M-08)
    adet: int             # depoya giren teslimat sayısı
    deger: Decimal        # girenlerin alış değeri; yalnızca değeri hesaplanmış teslimatlar
    degeri_belirsiz: int  # fiyatı henüz olmayan teslimat sayısı
    giren_kg: Decimal
    satilan_kg: Decimal
    satis_tutari: Decimal


@dataclass(frozen=True)
class StokRaporu:
    siniflar: dict[KaliteSinifi, StokSatiri]
    toplam_kg: Decimal
    sinif_bekleyen: Toplam
    teslimatlar: list[Teslimat]


@dataclass(frozen=True)
class AliciOzeti:
    alici: Alici
    satis: SatisToplami


@dataclass(frozen=True)
class AliciDokumu:
    alici: Alici
    satislar: list[Satis]
    satis: SatisToplami


# --- Yardımcılar -----------------------------------------------------------------------
def _gun(deger: object) -> date | None:
    """Boş -> None (sınırsız); date -> kendisi; metin -> M-03'ün tarih kuralı."""
    if deger is None or (isinstance(deger, str) and not deger.strip()):
        return None
    if isinstance(deger, date):
        return deger
    return fiyat.tarih_dogrula(deger)


def _icinde(gun: date, bas: date | None, bit: date | None) -> bool:
    return (bas is None or gun >= bas) and (bit is None or gun <= bit)


def _topla(degerler) -> Decimal:
    toplam = SIFIR
    for d in degerler:
        toplam = para.topla(toplam, d)
    return toplam


def _alinan_kg(teslimatlar: list[Teslimat]) -> Decimal:
    return _topla(t.net_kg for t in teslimatlar if teslimat.alinan_urun_mu(t))


def _odeme_gunu(o: Odeme) -> date:
    return takvim.gunu(o.zaman)


# --- Listeler --------------------------------------------------------------------------
def teslimat_listesi(ib: IsBirimi, bas: object, bit: object) -> list[Teslimat]:
    b, s = _gun(bas), _gun(bit)
    return [t for t in ib.tum_teslimatlar() if _icinde(t.tartim_gunu, b, s)]


def odeme_listesi(ib: IsBirimi, bas: object, bit: object) -> list[tuple[Odeme, Teslimat]]:
    b, s = _gun(bas), _gun(bit)
    teslimatlar = {t.no: t for t in ib.tum_teslimatlar()}
    return [(o, teslimatlar[o.teslimat_no]) for o in ib.tum_odemeler() if _icinde(_odeme_gunu(o), b, s)]


def avans_listesi(ib: IsBirimi, bas: object, bit: object) -> list[Avans]:
    b, s = _gun(bas), _gun(bit)
    return [a for a in ib.tum_avanslar() if _icinde(takvim.gunu(a.zaman), b, s)]


def satis_listesi(ib: IsBirimi, bas: object, bit: object) -> list[Satis]:
    b, s = _gun(bas), _gun(bit)
    return [x for x in ib.tum_satislar() if _icinde(takvim.gunu(x.zaman), b, s)]


def _satis_toplami(satislar: list[Satis]) -> SatisToplami:
    return SatisToplami(len(satislar), _topla(x.kg for x in satislar), _topla(x.tutar for x in satislar))


def alici_ozetleri(ib: IsBirimi) -> list[AliciOzeti]:
    satislar = ib.tum_satislar()
    return [AliciOzeti(a, _satis_toplami([x for x in satislar if x.alici_no == a.no])) for a in ib.alicilar()]


def alici_dokumu(ib: IsBirimi, alici_no: int | None) -> AliciDokumu:
    a = alici.bul_no(ib, alici_no)
    kendi = [x for x in ib.tum_satislar() if x.alici_no == a.no]
    return AliciDokumu(a, kendi, _satis_toplami(kendi))


def fiyat_gecmisi(ib: IsBirimi) -> list[FiyatSurumu]:
    return ib.tum_fiyat_surumleri()


# --- Üreticiler ------------------------------------------------------------------------
def uretici_ozetleri(ib: IsBirimi) -> list[UreticiOzeti]:
    teslimatlar = ib.tum_teslimatlar()
    odemeler = ib.tum_odemeler()
    sahibi = {t.no: t.uretici_no for t in teslimatlar}
    sonuc = []
    for u in ib.ureticiler():
        kendi = [t for t in teslimatlar if t.uretici_no == u.no]
        sonuc.append(UreticiOzeti(
            uretici=u, teslimat_sayisi=len(kendi), alinan_kg=_alinan_kg(kendi),
            acik_avans=avans.acik_avans(ib, u.no),
            odenen=_topla(o.odenecek for o in odemeler if sahibi[o.teslimat_no] == u.no)))
    return sonuc


def uretici_dokumu(ib: IsBirimi, uretici_no: int | None) -> UreticiDokumu:
    """UC-08 üretici hesap dökümü: teslimatlar, avanslar, ödemeler, kalan borç (açık avans)."""
    u = uretici.bul_no(ib, uretici_no)
    teslimatlar = ib.teslimatlar_uretici(u.no, None)
    kendi = {t.no for t in teslimatlar}
    odemeler = [o for o in ib.tum_odemeler() if o.teslimat_no in kendi]
    return UreticiDokumu(
        uretici=u, teslimatlar=teslimatlar,
        avanslar=[a for a in ib.tum_avanslar() if a.uretici_no == u.no],
        odemeler=odemeler, acik_avans=avans.acik_avans(ib, u.no),
        alinan_kg=_alinan_kg(teslimatlar), odenen=_topla(o.odenecek for o in odemeler))


# --- Dönem raporu ve günün özeti -----------------------------------------------------------
def donem_raporu(ib: IsBirimi, bas: object, bit: object) -> DonemRaporu:
    b, s = _gun(bas), _gun(bit)
    if b is None or s is None:
        raise ValueError("dönem raporu için başlangıç ve bitiş günü gerekir")
    if b > s:
        b, s = s, b
    teslimatlar = teslimat_listesi(ib, b, s)
    odemeler = [o for o, _ in odeme_listesi(ib, b, s)]
    avanslar = avans_listesi(ib, b, s)
    reddedilen = [t for t in teslimatlar if not teslimat.alinan_urun_mu(t)]
    bekleyen = [t for t in teslimatlar if teslimat.sinif_bekliyor_mu(t)]

    siniflar = {}
    for k in kalite.siniflar():
        bu = [t for t in teslimatlar if t.sinif is k and teslimat.alinan_urun_mu(t)]
        siniflar[k] = SinifToplami(len(bu), _topla(t.net_kg for t in bu),
                                   _topla(t.deger for t in bu if t.deger is not None))

    odeme = OdemeToplami(
        adet=len(odemeler), deger=_topla(o.deger for o in odemeler), kesinti=_topla(o.kesinti for o in odemeler),
        hak_edis=_topla(o.hak_edis for o in odemeler), dusulen_avans=_topla(o.dusulen_avans for o in odemeler),
        odenecek=_topla(o.odenecek for o in odemeler))

    ilk = max(b, s - timedelta(days=EN_UZUN_DONEM_GUN - 1))
    gunluk = []
    for i in range((s - ilk).days + 1):
        g = ilk + timedelta(days=i)
        o_gun = [t for t in teslimatlar if t.tartim_gunu == g]
        gunluk.append(GunlukAlim(g, len(o_gun), _alinan_kg(o_gun),
                                 _topla(o.odenecek for o in odemeler if _odeme_gunu(o) == g)))

    sahibi = {t.no: t.uretici_no for t in ib.tum_teslimatlar()}
    hareketli = {t.uretici_no for t in teslimatlar} | {sahibi[o.teslimat_no] for o in odemeler}
    ureticiler = []
    for u in ib.ureticiler():
        if u.no not in hareketli:
            continue
        kendi = [t for t in teslimatlar if t.uretici_no == u.no]
        ureticiler.append(UreticiHareketi(
            u, len(kendi), _alinan_kg(kendi),
            _topla(o.odenecek for o in odemeler if sahibi[o.teslimat_no] == u.no)))
    ureticiler.sort(key=lambda x: (-x.alinan_kg, x.uretici.no))

    return DonemRaporu(
        bas=b, bit=s, teslimat_sayisi=len(teslimatlar), alinan_kg=_alinan_kg(teslimatlar),
        reddedilen=Toplam(len(reddedilen), _topla(t.net_kg for t in reddedilen)),
        sinif_bekleyen=Toplam(len(bekleyen), _topla(t.net_kg for t in bekleyen)),
        siniflar=siniflar, odeme=odeme,
        avans_adet=len(avanslar), avans_tutar=_topla(a.tutar for a in avanslar),
        gunluk=gunluk, ureticiler=ureticiler, satis=_satis_toplami(satis_listesi(ib, b, s)))


def stok_raporu(ib: IsBirimi) -> StokRaporu:
    """docs/10 stokRaporu: sınıf bazında depodaki ürün. Kg M-08'den sorulur, burada hesaplanmaz.

    `teslimatlar` depoya girenlerdir; stok parti bazında tutulmadığı için hangisinin
    satıldığı bilinmez (ADR-009).
    """
    hepsi = ib.tum_teslimatlar()
    girenler = [t for t in hepsi if teslimat.depoya_girdi_mi(t)]
    satislar = ib.tum_satislar()
    bekleyen = [t for t in hepsi if teslimat.sinif_bekliyor_mu(t)]
    miktarlar = stok.stok(ib)
    siniflar = {}
    for k in kalite.siniflar():
        bu = [t for t in girenler if t.sinif is k]
        satis = _satis_toplami([x for x in satislar if x.sinif is k])
        siniflar[k] = StokSatiri(
            kg=miktarlar[k], adet=len(bu), deger=_topla(t.deger for t in bu if t.deger is not None),
            degeri_belirsiz=sum(1 for t in bu if t.deger is None),
            giren_kg=_topla(t.net_kg for t in bu), satilan_kg=satis.kg, satis_tutari=satis.tutar)
    return StokRaporu(siniflar=siniflar, toplam_kg=stok.toplam(miktarlar),
                      sinif_bekleyen=Toplam(len(bekleyen), _topla(t.net_kg for t in bekleyen)),
                      teslimatlar=girenler)


def gun_ozeti(ib: IsBirimi, gun: object, son: int = 8) -> GunOzeti:
    """Ana sayfa: o günün hareketleri ve bütün kayıtlardaki bekleyen işler."""
    g = _gun(gun)
    if g is None:
        raise ValueError("gün gerekir")
    hepsi = ib.tum_teslimatlar()
    bugun = [t for t in hepsi if t.tartim_gunu == g]
    odemeler = [o for o in ib.tum_odemeler() if _odeme_gunu(o) == g]
    odeme_bekleyen = [t for t in hepsi if teslimat.odeme_bekliyor_mu(t)]
    ureticiler = ib.ureticiler()
    return GunOzeti(
        gun=g, teslimat_sayisi=len(bugun), alinan_kg=_alinan_kg(bugun),
        odeme_sayisi=len(odemeler), odenen=_topla(o.odenecek for o in odemeler),
        sinif_bekleyen=sum(1 for t in hepsi if teslimat.sinif_bekliyor_mu(t)),
        fiyat_bekleyen=sum(1 for t in hepsi if teslimat.fiyat_bekliyor_mu(t)),
        odeme_bekleyen=len(odeme_bekleyen),
        odeme_bekleyen_deger=_topla(t.deger for t in odeme_bekleyen),
        acik_avans_toplami=_topla(avans.acik_avans(ib, u.no) for u in ureticiler),
        uretici_sayisi=len(ureticiler),
        son_teslimatlar=list(reversed(hepsi[-son:])) if son else [])
