"""M-12 Para ve Ağırlık (değer tipleri).

Gizlediği karar: tutarların ve ağırlıkların hassasiyeti ve yuvarlama yöntemi
(para: kuruş, 2 basamak; ağırlık: 0,1 kg, 1 basamak; yuvarlama yarım yukarı).
Yuvarlamanın HANGİ KALEMDE yapıldığı M-05'in kararıdır (ADR-006).

`float` hiçbir yerde kullanılmaz: dışarıdan gelen değerler metin olarak
çözülür, hesaplar `decimal.Decimal` ile ve geniş hassasiyetli bir bağlamda
yapılır.
"""
from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Context, Decimal, InvalidOperation

# Ara hesaplarda taşma olmasın diye geniş hassasiyet; yuvarlama yarım yukarı.
BAGLAM = Context(prec=100, rounding=ROUND_HALF_UP)

KURUS = Decimal("0.01")
ONDA_BIR_KG = Decimal("0.1")
SIFIR = Decimal("0")

# Kabul edilen sayısal metin: isteğe bağlı eksi işareti, rakamlar, isteğe bağlı
# ondalık kısım. Üslü gösterim, NaN, sonsuz, boşluk kabul edilmez.
# VARSAYIM: tam ve ondalık kısım en fazla 40 hane (aşırı uzun girdiye karşı).
_SAYI = re.compile(r"-?[0-9]{1,40}(\.[0-9]{1,40})?")


def ondalik_coz(metin: object) -> Decimal | None:
    """Metni Decimal'e çevirir; biçim geçersizse None döner.

    Değer hakkında (işaret, basamak) karar vermez; o kararı çağıran verir.
    """
    if not isinstance(metin, str) or not _SAYI.fullmatch(metin):
        return None
    try:
        d = Decimal(metin)
    except InvalidOperation:  # pragma: no cover - düzenli ifade bunu engeller
        return None
    if d == SIFIR:
        d = SIFIR  # "-0.0" gibi eksi sıfırı normalleştir
    return d


def basamak_uygun(d: Decimal, adim: Decimal) -> bool:
    """d, adim'in tam katı mı? (ör. 500.05 için 0.1 -> hayır, 500.00 için -> evet)

    VARSAYIM: Basamak denetimi değer üzerindendir; "500.00" kg geçerli 500,0 kg'dır.
    """
    try:
        return d == d.quantize(adim, context=BAGLAM)
    except InvalidOperation:
        return False


def kurusa_yuvarla(d: Decimal) -> Decimal:
    """Kuruşa yarım yukarı yuvarlar (3034.545 -> 3034.55)."""
    return d.quantize(KURUS, rounding=ROUND_HALF_UP, context=BAGLAM)


def carp(a: Decimal, b: Decimal) -> Decimal:
    """Tam (yuvarlanmamış) çarpım."""
    return BAGLAM.multiply(a, b)


def topla(a: Decimal, b: Decimal) -> Decimal:
    return BAGLAM.add(a, b)


def cikar(a: Decimal, b: Decimal) -> Decimal:
    return BAGLAM.subtract(a, b)


def para_metni(d: Decimal) -> str:
    """Para -> sabit 2 basamaklı metin: Decimal('186000') -> '186000.00'."""
    return format(_sifir_normal(kurusa_yuvarla(d)), "f")


def agirlik_metni(d: Decimal) -> str:
    """Ağırlık -> sabit 1 basamaklı metin: Decimal('500') -> '500.0'."""
    return format(_sifir_normal(d.quantize(ONDA_BIR_KG, rounding=ROUND_HALF_UP, context=BAGLAM)), "f")


def _sifir_normal(d: Decimal) -> Decimal:
    return abs(d) if d == SIFIR else d
