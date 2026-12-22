"""M-11 Takvim.

Gizlediği karar: "gün"ün ne zaman başlayıp bittiği ve hangi saat diliminin
kullanıldığı (V-04: Türkiye saatiyle takvim günü, 00:00:00–23:59:59).

Saati kendisi OKUMAZ; "şu an"ı Saat portundan alan modüller buraya bir an verir.
VARSAYIM: Türkiye saati sabit UTC+03:00 olarak alınır (2016'dan beri yaz saati
uygulaması yok); Windows'ta saat dilimi veritabanı (tzdata) bulunmayabileceği
için bölge adı yerine sabit fark kullanılır.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

TURKIYE = timezone(timedelta(hours=3))


def turkiye_saatine(an: datetime) -> datetime:
    """Anı Türkiye saatine çevirir. Saat dilimi olmayan an Türkiye saati sayılır."""
    if an.tzinfo is None:
        return an.replace(tzinfo=TURKIYE)
    return an.astimezone(TURKIYE)


def gunu(an: datetime) -> date:
    """Bir anın Türkiye saatine göre takvim günü."""
    return turkiye_saatine(an).date()


def ayni_gun(an1: datetime, an2: datetime) -> bool:
    return gunu(an1) == gunu(an2)


def tarih_coz(metin: object) -> date | None:
    """'2026-09-15' -> date; geçersizse None."""
    if not isinstance(metin, str) or len(metin) != 10:
        return None
    try:
        return date.fromisoformat(metin)
    except ValueError:
        return None


def an_coz(metin: object) -> datetime | None:
    """ISO 8601 anı çözer ('2026-09-15T14:00:00+03:00'); geçersizse None."""
    if not isinstance(metin, str) or not metin:
        return None
    try:
        return turkiye_saatine(datetime.fromisoformat(metin))
    except ValueError:
        return None


def an_metni(an: datetime) -> str:
    """Dışarıya gösterilen biçim: '2026-09-15T14:00:00+03:00'."""
    return turkiye_saatine(an).isoformat()


def siralama_anahtari(an: datetime) -> str:
    """Sözlük sırası zaman sırasıyla aynı olan sabit genişlikli metin."""
    return turkiye_saatine(an).isoformat(timespec="microseconds")
