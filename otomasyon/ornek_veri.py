"""Tanıtım için örnek veri: son 30 günün alım, ödeme ve avans hareketleri.

Ayrı veritabanlarına yazar (ornek_fistik.db, ornek_otomasyon.db); gerçek veriye dokunmaz.
Bütün kayıtlar çekirdeğin kullanım durumlarıyla, ayarlanabilir saatle geriye dönük oluşturulur;
yani kurallar (kesinti, avans düşümü, durum makinesi) gerçek kullanımla aynı şekilde işler.
Kişiler ve TC numaraları uydurmadır.

    .venv\\Scripts\\python.exe otomasyon\\ornek_veri.py
"""
from __future__ import annotations

import os
import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KOK / "src"), str(KOK)]

from fistik.kenar.saat import AyarlanabilirSaat  # noqa: E402
from fistik.kenar.sqlite_depo import SqliteDepo  # noqa: E402
from fistik.merkez.hatalar import IsHatasi  # noqa: E402
from fistik.merkez.kullanim import FistikSistemi  # noqa: E402
from fistik.merkez.takvim import TURKIYE  # noqa: E402
from otomasyon.kullanicilar import KullaniciDeposu  # noqa: E402

ORNEK_DB = KOK / "ornek_fistik.db"
ORNEK_KULLANICI_DB = KOK / "ornek_otomasyon.db"
KULLANICILAR = [("yonetici", "Ayşe Yılmaz", "yonetici", "yonetici123"),
                ("kantar", "Mehmet Demir", "kantar", "kantar123"),
                ("muhasebe", "Zeynep Kaya", "muhasebe", "muhasebe123")]
ADLAR = ["Ahmet Aslan", "Fatma Çelik", "Hasan Yıldız", "Emine Arslan", "Mustafa Doğan", "Hatice Kılıç",
         "İbrahim Öztürk", "Zehra Aydın", "Ali Kara", "Hacer Polat", "Yusuf Şahin", "Elif Koç",
         "Mehmet Güneş", "Sultan Erdem"]


def olustur(gun_sayisi: int = 30, tohum: int = 405) -> None:
    for p in (ORNEK_DB, ORNEK_KULLANICI_DB):
        for ek in ("", "-wal", "-shm"):
            Path(str(p) + ek).unlink(missing_ok=True)
    rnd = random.Random(tohum)
    saat = AyarlanabilirSaat()
    s = FistikSistemi(SqliteDepo(str(ORNEK_DB)), saat)
    k = KullaniciDeposu(str(ORNEK_KULLANICI_DB))
    for ad, adsoyad, rol, sifre in KULLANICILAR:
        k.ekle(ad, adsoyad, rol, sifre)

    bugun = datetime.now(TURKIYE).replace(hour=0, minute=0, second=0, microsecond=0)
    bas = bugun - timedelta(days=gun_sayisi - 1)
    an = lambda g, sa, dk=0: g.replace(hour=sa, minute=dk)  # noqa: E731

    saat.ayarla(an(bas, 8))
    ureticiler = []
    for i, ad in enumerate(ADLAR, start=1):
        u = s.uretici_kaydet(f"1{i:09d}{i % 10}", ad, f"05{rnd.randint(30, 59)}{rnd.randint(1000000, 9999999)}")
        ureticiler.append(u)

    bekleyen: list[int] = []
    taban = Decimal("400")
    for g in range(gun_sayisi):
        gun = bas + timedelta(days=g)
        if gun.weekday() == 6:  # pazar kapalı
            continue
        son_gun = g == gun_sayisi - 1
        taban += Decimal(rnd.randint(-6, 7))
        saat.ayarla(an(gun, 8, 5))
        s.fiyat_gir(gun.date().isoformat(), {"BIRINCI": f"{taban:.2f}", "IKINCI": f"{taban - 50:.2f}", "UCUNCU": f"{taban - 100:.2f}"})
        # bazı günler avans
        if rnd.random() < 0.35:
            u = rnd.choice(ureticiler)
            saat.ayarla(an(gun, 8, 30))
            try:
                s.avans_ver(u.no, f"{rnd.choice([2000, 3000, 5000, 7500, 10000])}.00", f"ornek-avans-{g}")
            except IsHatasi:
                pass
        for j in range(rnd.randint(3, 8) if not son_gun else 5):
            u = rnd.choice(ureticiler)
            saat.ayarla(an(gun, 9 + j, rnd.randint(0, 50)))
            dara = Decimal(rnd.randint(3, 15)) / 10
            net = Decimal(rnd.randint(80, 1400)) / 10
            t = s.teslimat_tart(u.tc, f"{net + dara:.1f}", f"{dara:.1f}")
            if son_gun and j >= 2:
                continue  # bugün: sınıf bekleyenler
            saat.ayarla(an(gun, 9 + j, 55))
            sinif = rnd.choices(["BIRINCI", "IKINCI", "UCUNCU", "RET"], weights=[55, 28, 13, 4])[0]
            s.sinif_ver(t.no, sinif)
            if sinif == "RET":
                continue
            if son_gun or (g >= gun_sayisi - 3 and rnd.random() < 0.5):
                bekleyen.append(t.no)  # ödeme bekleyenler
                continue
            saat.ayarla(an(gun, 17, rnd.randint(0, 50)))
            s.odeme_yap(t.no, f"ornek-odeme-{t.no}")
        if son_gun:  # bugünkü son tartım yeniden tartıldı: düzeltme geçmişi örneği
            saat.ayarla(an(gun, 15, 30))
            s.tartim_duzelt(t.no, f"{t.brut_kg + Decimal('1.2'):.1f}", f"{t.dara_kg:.1f}",
                            "Kantar sıfırlanmamıştı, yeniden tartıldı", "Mehmet Demir (kantar)")
    print(f"Örnek veri hazır: {ORNEK_DB.name}, {ORNEK_KULLANICI_DB.name}")
    print("Kullanıcılar: " + ", ".join(f"{a} / {sf} ({r})" for a, _, r, sf in KULLANICILAR))


if __name__ == "__main__":
    olustur()
