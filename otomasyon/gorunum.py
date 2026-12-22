"""Gösterim: çekirdeğin döndürdüğü kayıtları ekranın JSON biçimine çevirir.

Burada SQL, tablo adı ya da iş kuralı yoktur. Listeler, toplamlar ve raporlar
çekirdeğin M-09 Raporlama modülünden (FistikSistemi) gelir; o da kuralları sahibi
olan modüllere sorar (docs/10 §3). Bu modül yalnızca biçim ve arama süzgecidir.
"""
from __future__ import annotations

from decimal import Decimal

from fistik.kenar.api import odeme_no_metni, teslimat_no_metni, uretici_no_metni
from fistik.merkez import para, takvim
from fistik.merkez import teslimat as m02
from fistik.merkez.alici import Alici
from fistik.merkez.avans import Avans
from fistik.merkez.fiyat import FiyatSurumu
from fistik.merkez.odeme import Odeme
from fistik.merkez.rapor import AliciDokumu, AliciOzeti, DonemRaporu, GunOzeti, StokRaporu, UreticiDokumu, UreticiOzeti
from fistik.merkez.satis import Satis
from fistik.merkez.teslimat import Teslimat
from fistik.merkez.uretici import Uretici


def avans_no_metni(no: int) -> str:
    return f"A{no:06d}"


def alici_no_metni(no: int) -> str:
    return f"AL{no:06d}"


def satis_no_metni(no: int) -> str:
    return f"S{no:06d}"


def tc_maskele(tc: str) -> str:
    """KVKK: TC'nin yalnızca ilk 3 ve son 2 hanesi görünür."""
    return tc[:3] + "******" + tc[-2:] if len(tc) == 11 else "***"


def tl(d: Decimal | None) -> str | None:
    return None if d is None else para.para_metni(d)


def kg(d: Decimal | None) -> str | None:
    return None if d is None else para.agirlik_metni(d)


def uyar(ara: str, *alanlar: str) -> bool:
    """Arama kutusu: metin alanlardan birinde geçiyor mu (büyük/küçük harf duyarsız)."""
    ara = (ara or "").strip().casefold()
    return not ara or any(ara in (a or "").casefold() for a in alanlar)


# --- kayıtlar --------------------------------------------------------------------------
def teslimat(t: Teslimat, u: Uretici, tam_tc: bool = False) -> dict:
    return {
        "teslimatNo": teslimat_no_metni(t.no), "ureticiNo": uretici_no_metni(u.no), "ureticiAd": u.ad,
        "tc": u.tc if tam_tc else tc_maskele(u.tc),
        "tartimZamani": takvim.an_metni(t.tartim_zamani), "gun": t.tartim_gunu.isoformat(),
        "brutKg": kg(t.brut_kg), "daraKg": kg(t.dara_kg), "netKg": kg(t.net_kg),
        "durum": t.durum.value, "sinif": t.sinif.value if t.sinif else None,
        "alinanUrun": m02.alinan_urun_mu(t),  # toplamlarda sayılır mı: çekirdek söyler (B-33)
        "fiyatVar": t.birim_fiyatlar is not None,
        "birimFiyatlar": {k.value: tl(v) for k, v in t.birim_fiyatlar.items()} if t.birim_fiyatlar else None,
        "deger": tl(t.deger),
    }


def odeme(o: Odeme) -> dict:
    return {"odemeNo": odeme_no_metni(o.no), "teslimatNo": teslimat_no_metni(o.teslimat_no),
            "deger": tl(o.deger), "kesinti": tl(o.kesinti), "hakEdis": tl(o.hak_edis),
            "dusulenAvans": tl(o.dusulen_avans), "odenecek": tl(o.odenecek), "zaman": takvim.an_metni(o.zaman)}


def odeme_satiri(o: Odeme, t: Teslimat, u: Uretici) -> dict:
    return {**odeme(o), "ureticiNo": uretici_no_metni(u.no), "ureticiAd": u.ad,
            "netKg": kg(t.net_kg), "sinif": t.sinif.value if t.sinif else None}


def avans(a: Avans, u: Uretici) -> dict:
    return {"avansNo": avans_no_metni(a.no), "ureticiNo": uretici_no_metni(u.no), "ureticiAd": u.ad,
            "tutar": tl(a.tutar), "kalan": tl(a.kalan), "durum": a.durum.value, "zaman": takvim.an_metni(a.zaman)}


def alici_ozeti(o: AliciOzeti | AliciDokumu) -> dict:
    return {"aliciNo": alici_no_metni(o.alici.no), "ad": o.alici.ad, "telefon": o.alici.telefon,
            "satisSayisi": o.satis.adet, "toplamKg": kg(o.satis.kg), "toplamTutar": tl(o.satis.tutar)}


def alici_dokumu(d: AliciDokumu) -> dict:
    return {**alici_ozeti(d), "satislar": [satis(s, d.alici) for s in reversed(d.satislar)]}


def satis(s: Satis, a: Alici) -> dict:
    return {"satisNo": satis_no_metni(s.no), "aliciNo": alici_no_metni(a.no), "alici": a.ad, "sinif": s.sinif.value, "kg": kg(s.kg),
            "birimFiyat": tl(s.birim_fiyat), "tutar": tl(s.tutar), "zaman": takvim.an_metni(s.zaman)}


def fiyat(f: FiyatSurumu) -> dict:
    return {"tarih": f.tarih.isoformat(), **{k.value: tl(v) for k, v in f.fiyatlar.items()},
            "gecerlilikBaslangici": takvim.an_metni(f.gecerlilik_baslangici)}


def uretici_ozeti(o: UreticiOzeti) -> dict:
    u = o.uretici
    return {"ureticiNo": uretici_no_metni(u.no), "ad": u.ad, "tc": tc_maskele(u.tc), "telefon": u.telefon,
            "teslimatSayisi": o.teslimat_sayisi, "toplamKg": kg(o.alinan_kg),
            "acikAvans": tl(o.acik_avans), "toplamOdenen": tl(o.odenen)}


def uretici_dokumu(d: UreticiDokumu, tam_tc: bool) -> dict:
    u = d.uretici
    return {"ureticiNo": uretici_no_metni(u.no), "ad": u.ad, "tc": u.tc if tam_tc else tc_maskele(u.tc),
            "telefon": u.telefon,
            "teslimatlar": [teslimat(t, u) for t in reversed(d.teslimatlar)],
            "avanslar": [avans(a, u) for a in reversed(d.avanslar)],
            "odemeler": [odeme(o) for o in reversed(d.odemeler)],
            "acikAvans": tl(d.acik_avans), "toplamKg": kg(d.alinan_kg), "toplamOdenen": tl(d.odenen)}


# --- rapor ve ana sayfa ------------------------------------------------------------------
def gunluk(r: DonemRaporu) -> list[dict]:
    return [{"gun": g.gun.isoformat(), "teslimat": g.teslimat_sayisi, "kg": kg(g.alinan_kg), "odenen": tl(g.odenen)}
            for g in r.gunluk]


def rapor(r: DonemRaporu) -> dict:
    o = r.odeme
    return {
        "bas": r.bas.isoformat(), "bit": r.bit.isoformat(),
        "teslimatSayisi": r.teslimat_sayisi, "toplamKg": kg(r.alinan_kg),
        "reddedilen": {"adet": r.reddedilen.adet, "kg": kg(r.reddedilen.kg)},
        "siniflandirmaBekleyen": {"adet": r.sinif_bekleyen.adet, "kg": kg(r.sinif_bekleyen.kg)},
        "siniflar": [{"sinif": k.value, "adet": s.adet, "kg": kg(s.kg), "deger": tl(s.deger)} for k, s in r.siniflar.items()],
        "odeme": {"adet": o.adet, "deger": tl(o.deger), "kesinti": tl(o.kesinti), "hakEdis": tl(o.hak_edis),
                  "dusulenAvans": tl(o.dusulen_avans), "odenecek": tl(o.odenecek)},
        "avans": {"adet": r.avans_adet, "tutar": tl(r.avans_tutar)},
        "satis": {"adet": r.satis.adet, "kg": kg(r.satis.kg), "tutar": tl(r.satis.tutar)},
        "gunluk": gunluk(r),
        "ureticiler": [{"ureticiNo": uretici_no_metni(x.uretici.no), "ad": x.uretici.ad, "teslimat": x.teslimat_sayisi,
                        "kg": kg(x.alinan_kg), "odenen": tl(x.odenen)} for x in r.ureticiler],
    }


def stok(r: StokRaporu, ureticiler: dict[int, Uretici]) -> dict:
    return {
        "siniflar": [{"sinif": k.value, "kg": kg(s.kg), "adet": s.adet, "deger": tl(s.deger),
                      "degeriBelirsiz": s.degeri_belirsiz, "girenKg": kg(s.giren_kg),
                      "satilanKg": kg(s.satilan_kg), "satisTutari": tl(s.satis_tutari)} for k, s in r.siniflar.items()],
        "toplamKg": kg(r.toplam_kg),
        "sinifBekleyen": {"adet": r.sinif_bekleyen.adet, "kg": kg(r.sinif_bekleyen.kg)},
        "teslimatlar": [teslimat(t, ureticiler[t.uretici_no]) for t in reversed(r.teslimatlar)],
    }


def pano(g: GunOzeti, ureticiler: dict[int, Uretici]) -> dict:
    return {
        "bugun": g.gun.isoformat(),
        "bugunTeslimat": g.teslimat_sayisi, "bugunKg": kg(g.alinan_kg),
        "bugunOdenen": tl(g.odenen), "bugunOdemeSayisi": g.odeme_sayisi,
        "siniflandirmaBekleyen": g.sinif_bekleyen, "fiyatBekleyen": g.fiyat_bekleyen,
        "odemeBekleyen": g.odeme_bekleyen, "odemeBekleyenDeger": tl(g.odeme_bekleyen_deger),
        "acikAvansToplami": tl(g.acik_avans_toplami), "ureticiSayisi": g.uretici_sayisi,
        "sonTeslimatlar": [teslimat(t, ureticiler[t.uretici_no]) for t in g.son_teslimatlar],
    }


def yuzde(oran: Decimal) -> str:
    """Decimal('0.02') -> '2' (gösterim için)."""
    return format((oran * 100).normalize(), "f")
