"""M-02 Teslimat.

Gizlediği karar: bir teslimatın yaşam döngüsü — hangi durumda hangi işleme
izin verildiği (DM-1, docs/08). Bütün durum geçişleri bu modülde, aşağıdaki
GEÇİŞ TABLOSU üzerinden yapılır; başka modül durumu doğrudan değiştiremez.
Tabloda olmayan hücre "—" demektir: işlem reddedilir ve teslimatın HİÇBİR
alanı değişmez.

Stoku yalnızca bu modül, teslimatı değiştiren işlemin içinde günceller
(ADR-007). Sözleşmeler: S-02, S-04, S-07 ve S-03'ün "fiyat bağla" kısmı.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from . import fiyat, hakedis, hatalar, kalite, para, stok, takvim, uretici
from .fiyat import FiyatSurumu
from .kalite import KaliteSinifi
from .portlar import IsBirimi


class TeslimatDurumu(Enum):
    TARTILDI = "TARTILDI"
    SINIFLANDIRILDI = "SINIFLANDIRILDI"
    REDDEDILDI = "REDDEDILDI"
    ODENDI = "ODENDI"


class Olay(Enum):
    SINIF_VER = "sınıf ver"
    RET_VER = "ret ver"
    FIYAT_BAGLA = "fiyat bağla"
    DUZELT = "tartımı düzelt"
    ODE = "öde"


_D = TeslimatDurumu
# DM-1 geçiş tablosu: (durum, olay) -> yeni durum. Koşullar (köşeli parantez)
# ilgili işlemde ayrıca denetlenir. İptal ve itiraz sözleşmede yok ("?" hücreleri).
GECISLER: dict[tuple[TeslimatDurumu, Olay], TeslimatDurumu] = {
    (_D.TARTILDI, Olay.SINIF_VER): _D.SINIFLANDIRILDI,
    (_D.TARTILDI, Olay.RET_VER): _D.REDDEDILDI,
    (_D.TARTILDI, Olay.FIYAT_BAGLA): _D.TARTILDI,            # [fiyat yok]
    (_D.TARTILDI, Olay.DUZELT): _D.TARTILDI,                 # [gerekçe var]
    (_D.SINIFLANDIRILDI, Olay.FIYAT_BAGLA): _D.SINIFLANDIRILDI,  # [değer yok]
    (_D.SINIFLANDIRILDI, Olay.DUZELT): _D.SINIFLANDIRILDI,   # [gerekçe var]
    (_D.SINIFLANDIRILDI, Olay.ODE): _D.ODENDI,               # [değer var]
}
# "—" hücrelerinin varsayılan hata kodu GECERSIZ_DURUM; bunun istisnaları:
OZEL_RED_KODLARI: dict[tuple[TeslimatDurumu, Olay], str] = {
    (_D.ODENDI, Olay.ODE): hatalar.ZATEN_ODENDI,
}


@dataclass(frozen=True)
class Teslimat:
    no: int
    uretici_no: int
    brut_kg: Decimal
    dara_kg: Decimal
    net_kg: Decimal
    durum: TeslimatDurumu
    sinif: KaliteSinifi | None
    birim_fiyatlar: dict[KaliteSinifi, Decimal] | None
    deger: Decimal | None
    tartim_zamani: datetime

    @property
    def tartim_gunu(self) -> date:
        return takvim.gunu(self.tartim_zamani)


@dataclass(frozen=True)
class Duzeltme:
    teslimat_no: int
    eski_brut_kg: Decimal
    eski_dara_kg: Decimal
    eski_net_kg: Decimal
    yeni_brut_kg: Decimal
    yeni_dara_kg: Decimal
    yeni_net_kg: Decimal
    gerekce: str
    kullanici: str
    zaman: datetime


# --- Geçiş denetimi ----------------------------------------------------------
def gecis_hedefi(durum: TeslimatDurumu, olay: Olay) -> TeslimatDurumu:
    """Tablodaki hedef durum; "—" hücresinde hata fırlatır."""
    hedef = GECISLER.get((durum, olay))
    if hedef is None:
        kod = OZEL_RED_KODLARI.get((durum, olay), hatalar.GECERSIZ_DURUM)
        raise hatalar.cakisma(kod, f"{durum.value} durumundaki teslimata '{olay.value}' uygulanamaz")
    return hedef


# --- Ağırlık -----------------------------------------------------------------
def _agirlik_coz(deger: object, ad: str) -> Decimal:
    if deger is None or (isinstance(deger, str) and not deger.strip()):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, f"{ad} zorunlu")
    d = para.ondalik_coz(deger)
    if d is None or d < para.SIFIR or not para.basamak_uygun(d, para.ONDA_BIR_KG):
        raise hatalar.gecersiz(hatalar.GECERSIZ_AGIRLIK,
                               f"{ad} 0 ya da pozitif, en fazla 0,1 kg hassasiyetinde olmalı")
    return d


def agirliklari_dogrula(brut: object, dara: object) -> tuple[Decimal, Decimal, Decimal]:
    """V-05: brüt, dara ≥ 0 ve 0,1 kg hassasiyetinde; net = brüt − dara > 0 (INV-06)."""
    b = _agirlik_coz(brut, "brutKg")
    d = _agirlik_coz(dara, "daraKg")
    net = para.cikar(b, d)
    if net <= para.SIFIR:
        raise hatalar.gecersiz(hatalar.GECERSIZ_AGIRLIK, "net ağırlık (brüt − dara) 0'dan büyük olmalı")
    return b, d, net


def _deger_hesapla(net: Decimal, sinif: KaliteSinifi | None,
                   fiyatlar: dict[KaliteSinifi, Decimal] | None) -> Decimal | None:
    """INV-11: sınıf ve fiyat varsa net × fiyat[sınıf] (kuruşa yuvarlanmış)."""
    if sinif is None or fiyatlar is None:
        return None
    return hakedis.teslimat_degeri(net, fiyatlar[sinif])


# --- İşlemler ----------------------------------------------------------------
def sorgula(ib: IsBirimi, teslimat_no: int | None) -> Teslimat:
    t = ib.teslimat_getir(teslimat_no) if teslimat_no is not None else None
    if t is None:
        raise hatalar.bulunamadi(hatalar.TESLIMAT_BULUNAMADI, "teslimat bulunamadı")
    return t


def tart(ib: IsBirimi, tc: object, brut: object, dara: object, an: datetime) -> Teslimat:
    """S-02: yeni teslimat TARTILDI; tartım anında geçerli fiyat dondurulur (V-01)."""
    uretici.tc_dogrula(tc)
    b, d, net = agirliklari_dogrula(brut, dara)
    u = uretici.bul_tc(ib, tc)
    t = Teslimat(no=0, uretici_no=u.no, brut_kg=b, dara_kg=d, net_kg=net,
                 durum=TeslimatDurumu.TARTILDI, sinif=None,
                 birim_fiyatlar=fiyat.gecerli_fiyatlar(ib, an), deger=None,
                 tartim_zamani=an)
    no = ib.teslimat_ekle(t)
    return replace(t, no=no)


def sinif_ver(ib: IsBirimi, teslimat_no: int | None, karar_metni: object) -> Teslimat:
    """S-04: sınıf -> SINIFLANDIRILDI (+stok); RET -> REDDEDILDI (değer 0,00)."""
    t = sorgula(ib, teslimat_no)
    karar = kalite.karar_coz(karar_metni)
    if karar == kalite.RET:
        hedef = gecis_hedefi(t.durum, Olay.RET_VER)
        yeni = replace(t, durum=hedef, sinif=None, deger=para.SIFIR)
    else:
        assert isinstance(karar, KaliteSinifi)
        hedef = gecis_hedefi(t.durum, Olay.SINIF_VER)
        yeni = replace(t, durum=hedef, sinif=karar,
                       deger=_deger_hesapla(t.net_kg, karar, t.birim_fiyatlar))
        stok.ekle(ib, karar, t.net_kg)
    ib.teslimat_guncelle(yeni)
    return yeni


def tartimi_duzelt(ib: IsBirimi, teslimat_no: int | None, brut: object, dara: object,
                   gerekce: object, kullanici: str, an: datetime) -> Teslimat:
    """S-07: net yeniden hesaplanır; sınıflandırılmışsa değer ve stok da. İz kaydı eklenir."""
    t = sorgula(ib, teslimat_no)
    if gerekce is None or not isinstance(gerekce, str) or not gerekce.strip():
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "gerekçe zorunlu")
    b, d, net = agirliklari_dogrula(brut, dara)
    hedef = gecis_hedefi(t.durum, Olay.DUZELT)
    yeni = replace(t, durum=hedef, brut_kg=b, dara_kg=d, net_kg=net,
                   deger=_deger_hesapla(net, t.sinif, t.birim_fiyatlar)
                   if t.durum == TeslimatDurumu.SINIFLANDIRILDI else t.deger)
    if t.durum == TeslimatDurumu.SINIFLANDIRILDI and t.sinif is not None:
        # Önce ekle, sonra çıkar: ara adım değil, yalnızca SON stok eksiye düşerse reddedilir (INV-12).
        stok.ekle(ib, t.sinif, net)
        stok.cikar(ib, t.sinif, t.net_kg)
    ib.teslimat_guncelle(yeni)
    ib.duzeltme_ekle(Duzeltme(t.no, t.brut_kg, t.dara_kg, t.net_kg, b, d, net,
                              gerekce.strip(), kullanici, an))
    return yeni


def fiyat_bagla(ib: IsBirimi, surum: FiyatSurumu) -> int:
    """S-03: o gün fiyatsız tartılmış teslimatlara bu sürümün fiyatları bağlanır (V-03);
    sınıflandırılmış olanların değeri o an hesaplanır. Bağlanmış fiyat değişmez (INV-09).
    Yalnızca tablodaki [fiyat yok] / [değer yok] hücreleri etkilenir; REDDEDILDI ve
    ODENDI teslimatlara dokunulmaz ("—")."""
    sayi = 0
    for t in ib.fiyatsiz_teslimatlar(surum.tarih):
        if t.birim_fiyatlar is not None or (t.durum, Olay.FIYAT_BAGLA) not in GECISLER:
            continue
        if t.durum == TeslimatDurumu.SINIFLANDIRILDI and t.deger is not None:
            continue
        hedef = gecis_hedefi(t.durum, Olay.FIYAT_BAGLA)
        fiyatlar = dict(surum.fiyatlar)
        ib.teslimat_guncelle(replace(t, durum=hedef, birim_fiyatlar=fiyatlar,
                                     deger=_deger_hesapla(t.net_kg, t.sinif, fiyatlar)))
        sayi += 1
    return sayi


def odemeye_hazir(t: Teslimat) -> Decimal:
    """M-07 için: "öde" olayına izin var mı? Varsa teslimat değerini döner.

    ODENDI -> ZATEN_ODENDI; TARTILDI/REDDEDILDI -> GECERSIZ_DURUM;
    SINIFLANDIRILDI ama değer yok -> DEGER_HESAPLANMADI.
    """
    gecis_hedefi(t.durum, Olay.ODE)
    if t.deger is None:
        raise hatalar.cakisma(hatalar.DEGER_HESAPLANMADI, "teslimatın değeri hesaplanmadı (fiyat yok)")
    return t.deger


# --- Durum soruları (ekranlar ve M-09 durum makinesini kopyalamaz, buraya sorar) ---
# Kullanıcının tetiklediği olaylar; "fiyat bağla"yı sistem kendisi tetikler.
KULLANICI_OLAYLARI = (Olay.SINIF_VER, Olay.RET_VER, Olay.DUZELT, Olay.ODE)


def izinli_olaylar(t: Teslimat) -> list[Olay]:
    """Bu teslimata şu an yapılabilecek kullanıcı işlemleri: DM-1 tablosu ve koşulları.

    "öde" yalnızca değer hesaplanmışsa izinlidir ([değer var]). "tartımı düzelt"in
    [gerekçe var] koşulu isteğe bağlıdır, burada değil işlemin kendisinde denetlenir.
    """
    return [olay for olay in KULLANICI_OLAYLARI
            if (t.durum, olay) in GECISLER and (olay is not Olay.ODE or t.deger is not None)]


def alinan_urun_mu(t: Teslimat) -> bool:
    """VARSAYIM (B-33 açık): raporlardaki "alınan ürün" reddedilmemiş teslimattır."""
    return t.durum is not TeslimatDurumu.REDDEDILDI


def depoya_girdi_mi(t: Teslimat) -> bool:
    """INV-07'nin giriş tarafı: sınıf verilen teslimat depoya girmiştir (çıkış M-13 Satış'tır)."""
    return t.sinif is not None


def sinif_bekliyor_mu(t: Teslimat) -> bool:
    return (t.durum, Olay.SINIF_VER) in GECISLER


def fiyat_bekliyor_mu(t: Teslimat) -> bool:
    """Tartım anında fiyat yoktu ve fiyat girilince bu teslimata bağlanacak."""
    return t.birim_fiyatlar is None and (t.durum, Olay.FIYAT_BAGLA) in GECISLER


def odeme_bekliyor_mu(t: Teslimat) -> bool:
    return Olay.ODE in izinli_olaylar(t)


def odendi_isaretle(ib: IsBirimi, t: Teslimat) -> Teslimat:
    """YALNIZCA M-07 Ödeme çağırır, ödeme işleminin içinde."""
    odemeye_hazir(t)
    yeni = replace(t, durum=gecis_hedefi(t.durum, Olay.ODE))
    ib.teslimat_guncelle(yeni)
    return yeni


def uretici_teslimatlari(ib: IsBirimi, uretici_no: int | None, tarih: object | None) -> list[Teslimat]:
    """Tartım zamanına göre artan; eşitlikte teslimat no (docs/12 §5)."""
    u = uretici.bul_no(ib, uretici_no)
    gun = fiyat.tarih_dogrula(tarih) if tarih is not None else None
    return ib.teslimatlar_uretici(u.no, gun)


def gecmis(ib: IsBirimi, teslimat_no: int) -> list[Duzeltme]:
    return ib.duzeltmeler(teslimat_no)
