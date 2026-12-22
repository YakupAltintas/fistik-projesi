"""Fıstık Alım Otomasyonu: çekirdeğin ikinci sürücü bağdaştırıcısı (yönetim paneli).

Mimari (hexagonal, ADR-001):
  * YAZAN her işlem (kayıt, tartım, sınıf, düzeltme, avans, ödeme, fiyat) çekirdeğin
    kullanım durumlarına (FistikSistemi) gider. Para, durum makinesi, avans sınırı,
    bölünmez ödeme gibi bütün kurallar orada; bu dosyada iş kuralı YOK.
  * OKUYAN listeler ve raporlar da çekirdekten gelir: M-09 Raporlama (merkez/rapor.py)
    kayıtları okuma portlarıyla alır, kuralları sahibi olan modüllere sorar (docs/10 §3).
    Hangi teslimata hangi işlemin yapılabileceğini de ekran değil çekirdek söyler (DM-1).
  * Kullanıcı, rol, oturum ve işlem günlüğü ayrı bir veritabanındadır (kullanicilar.py).
  * HTTP sözleşmesi (src/fistik/kenar/api.py) ve testler değişmez; bu uygulama onlardan bağımsızdır.
"""
from __future__ import annotations

import html
import json
import os
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from fistik.kenar.api import (HTTP_KODLARI, _no_coz, odeme_no_metni, teslimat_no_metni,
                              uretici_no_metni)
from fistik.kenar.saat import SistemSaati
from fistik.kenar.sqlite_depo import SqliteDepo
from fistik.merkez import para, takvim
from fistik.merkez import teslimat as m02
from fistik.merkez.hatalar import IsHatasi
from fistik.merkez.kullanim import FistikSistemi

from .kullanicilar import ROLLER, YETKILER, KullaniciDeposu, YetkiHatasi
from . import gorunum as gr
from .gorunum import tc_maskele

KOK = Path(__file__).resolve().parents[1]
STATIK = Path(__file__).parent / "statik"
CEREZ = "fistik_oturum"


# --- biçim yardımcıları (yalnızca gösterim) --------------------------------------------
def _binlik(t: str) -> str:
    eksi = t.startswith("-")
    t = t.lstrip("-")
    g = []
    while len(t) > 3:
        g.insert(0, t[-3:]); t = t[:-3]
    g.insert(0, t)
    return ("-" if eksi else "") + ".".join(g)


def tl(m: str | None) -> str:
    if m is None:
        return "—"
    t, _, k = m.partition(".")
    return f"{_binlik(t)},{(k or '00').ljust(2, '0')} TL"


def kg(m: str | None) -> str:
    if m is None:
        return "—"
    t, _, k = m.partition(".")
    return f"{_binlik(t)},{k or '0'} kg"


def zaman(iso: str | None) -> str:
    if not iso:
        return "—"
    return f"{iso[8:10]}.{iso[5:7]}.{iso[0:4]} {iso[11:16]}"


def gun_tr(g: str) -> str:
    return f"{g[8:10]}.{g[5:7]}.{g[0:4]}"


SINIF_AD = {"BIRINCI": "1. sınıf", "IKINCI": "2. sınıf", "UCUNCU": "3. sınıf", None: "—"}
DURUM_AD = {"TARTILDI": "Tartıldı", "SINIFLANDIRILDI": "Sınıflandırıldı", "ODENDI": "Ödendi", "REDDEDILDI": "Reddedildi"}


def bugun() -> str:
    return takvim.turkiye_saatine(datetime.now().astimezone()).date().isoformat()


def _tarih(m: str | None, varsayilan: str) -> str:
    if not m:
        return varsayilan
    try:
        return date.fromisoformat(m).isoformat()
    except ValueError:
        raise YetkiHatasi("GECERSIZ_TARIH", "Tarih YYYY-AA-GG biçiminde olmalı.", 422) from None


async def govde(request: Request) -> dict[str, Any]:
    """Ham JSON; sayılar float'a çevrilmez. Değerler çekirdeğe metin olarak gider."""
    ham = await request.body()
    try:
        v = json.loads(ham or b"{}", parse_float=Decimal)
    except ValueError:
        return {}
    if not isinstance(v, dict):
        return {}
    return {k: (format(x, "f") if isinstance(x, Decimal) else str(x) if isinstance(x, int) and not isinstance(x, bool) else x)
            for k, x in v.items()}


def olustur(db_yolu: str | None = None, kullanici_db: str | None = None) -> FastAPI:
    db_yolu = db_yolu or os.environ.get("FISTIK_DB") or str(KOK / "fistik.db")
    kullanici_db = kullanici_db or os.environ.get("FISTIK_OTOMASYON_DB") or str(KOK / "otomasyon.db")
    sistem = FistikSistemi(SqliteDepo(db_yolu), SistemSaati())  # şemayı da kurar
    kullanicilar = KullaniciDeposu(kullanici_db)

    app = FastAPI(title="Fıstık Alım Otomasyonu", docs_url=None, redoc_url=None, openapi_url=None)

    # --- hata biçimi ----------------------------------------------------------------
    @app.exception_handler(IsHatasi)
    async def _is(_: Request, e: IsHatasi):
        return JSONResponse({"hata": e.kod, "mesaj": e.mesaj}, status_code=HTTP_KODLARI[e.tur])

    @app.exception_handler(YetkiHatasi)
    async def _yetki(_: Request, e: YetkiHatasi):
        return JSONResponse({"hata": e.kod, "mesaj": e.mesaj}, status_code=e.durum)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, e: StarletteHTTPException):
        return JSONResponse({"hata": "BULUNAMADI" if e.status_code == 404 else "HTTP_HATASI", "mesaj": str(e.detail)},
                            status_code=e.status_code)

    # --- oturum ve yetki ------------------------------------------------------------
    def oturum(request: Request) -> dict:
        k = kullanicilar.oturum(request.cookies.get(CEREZ))
        if k is None:
            raise YetkiHatasi("OTURUM_YOK", "Oturum süresi doldu. Lütfen yeniden giriş yapın.", 401)
        return k

    def yetki(islem: str):
        def kontrol(k: dict = Depends(oturum)) -> dict:
            if k["rol"] not in YETKILER[islem]:
                raise YetkiHatasi("YETKI_YOK", f"Bu işlem için yetkiniz yok ({ROLLER[k['rol']]}).", 403)
            return k
        return kontrol

    def ben_cevabi(k: dict) -> dict:
        kural = sistem.kurallar()  # oran ve sınırların tek adresi çekirdektir (M-05, M-06)
        return {**k, "rolAd": ROLLER[k["rol"]], "yetkiler": sorted(i for i, r in YETKILER.items() if k["rol"] in r),
                "kurallar": {"kesintiYuzde": gr.yuzde(kural["kesinti_orani"]),
                             "avansSiniri": para.para_metni(kural["avans_siniri"])}}

    def uretici_haritasi() -> dict:
        return {o.uretici.no: o.uretici for o in sistem.uretici_ozetleri()}

    def cerezli(cevap: dict, belirtec: str) -> JSONResponse:
        r = JSONResponse(cevap)
        r.set_cookie(CEREZ, belirtec, httponly=True, samesite="strict", max_age=12 * 3600, path="/")
        return r

    def no(onek: str, metin: str) -> int:
        n = _no_coz(onek, (metin or "").strip().upper())
        if n is None:
            raise YetkiHatasi("BULUNAMADI", "Numara geçersiz.", 404)
        return n

    # --- kurulum, giriş, çıkış --------------------------------------------------------
    @app.get("/api/kurulum")
    def kurulum_durumu():
        return {"gerekli": kullanicilar.kurulum_gerekli()}

    @app.post("/api/kurulum")
    async def kurulum(request: Request):
        g = await govde(request)
        if not kullanicilar.kurulum_gerekli():
            raise YetkiHatasi("KURULUM_YAPILDI", "Kurulum zaten yapılmış.", 409)
        kullanicilar.ekle(g.get("kullaniciAdi") or "", g.get("adSoyad") or "", "yonetici", g.get("sifre") or "")
        belirtec = kullanicilar.giris(g.get("kullaniciAdi") or "", g.get("sifre") or "")
        k = kullanicilar.oturum(belirtec)
        kullanicilar.kaydet(k["kullaniciAdi"], "Kurulum", "İlk yönetici hesabı oluşturuldu")
        return cerezli(ben_cevabi(k), belirtec)

    @app.post("/api/giris")
    async def giris(request: Request):
        g = await govde(request)
        belirtec = kullanicilar.giris(g.get("kullaniciAdi") or "", g.get("sifre") or "")
        k = kullanicilar.oturum(belirtec)
        kullanicilar.kaydet(k["kullaniciAdi"], "Giriş", "")
        return cerezli(ben_cevabi(k), belirtec)

    @app.post("/api/cikis")
    def cikis(request: Request):
        kullanicilar.cikis(request.cookies.get(CEREZ))
        r = JSONResponse({"cikis": True})
        r.delete_cookie(CEREZ, path="/")
        return r

    @app.get("/api/ben")
    def ben(k: dict = Depends(oturum)):
        return ben_cevabi(k)

    @app.post("/api/sifre")
    async def sifre_degistir(request: Request, k: dict = Depends(oturum)):
        g = await govde(request)
        kullanicilar.sifre_degistir(k["kullaniciAdi"], g.get("eski") or "", g.get("yeni") or "")
        kullanicilar.kaydet(k["kullaniciAdi"], "Şifre değişikliği", "")
        return {"tamam": True}

    # --- kullanıcı yönetimi -------------------------------------------------------------
    @app.get("/api/kullanicilar")
    def kullanici_listesi(k: dict = Depends(yetki("kullanici"))):
        return {"kullanicilar": kullanicilar.liste(), "roller": ROLLER}

    @app.post("/api/kullanicilar", status_code=201)
    async def kullanici_ekle(request: Request, k: dict = Depends(yetki("kullanici"))):
        g = await govde(request)
        kullanicilar.ekle(g.get("kullaniciAdi") or "", g.get("adSoyad") or "", g.get("rol") or "", g.get("sifre") or "")
        kullanicilar.kaydet(k["kullaniciAdi"], "Kullanıcı eklendi", f"{g.get('kullaniciAdi')} ({ROLLER.get(g.get('rol'), '?')})")
        return {"tamam": True}

    @app.patch("/api/kullanicilar/{ad}")
    async def kullanici_guncelle(ad: str, request: Request, k: dict = Depends(yetki("kullanici"))):
        g = await govde(request)
        aktif = g.get("aktif")
        kullanicilar.guncelle(ad, rol=g.get("rol"), aktif=None if aktif is None else bool(aktif), sifre=g.get("sifre"))
        degisen = ", ".join(x for x in ("rol" if g.get("rol") else "", "durum" if aktif is not None else "",
                                         "şifre" if g.get("sifre") else "") if x)
        kullanicilar.kaydet(k["kullaniciAdi"], "Kullanıcı güncellendi", f"{ad}: {degisen}")
        return {"tamam": True}

    @app.get("/api/gunluk")
    def gunluk(k: dict = Depends(yetki("gunluk"))):
        return kullanicilar.gunluk()

    # --- pano -------------------------------------------------------------------------
    @app.get("/api/pano")
    def pano(k: dict = Depends(oturum)):
        b = bugun()
        p = gr.pano(sistem.gun_ozeti(b), uretici_haritasi())
        p["stok"] = {s.value: para.agirlik_metni(m) for s, m in sistem.stok().items()}
        try:
            f = sistem.fiyat_getir(b)
            p["fiyat"] = {s.value: para.para_metni(m) for s, m in f.fiyatlar.items()}
        except IsHatasi:
            p["fiyat"] = None
        bit = date.fromisoformat(b)
        p["seri"] = gr.gunluk(sistem.donem_raporu(bit - timedelta(days=13), bit))
        return p

    # --- depo (stok) ----------------------------------------------------------------------
    @app.get("/api/stok")
    def stok(k: dict = Depends(oturum)):
        r = sistem.stok_raporu()  # üretici listesinden önce okunur: arada gelen kayıt eksik kalmaz
        return gr.stok(r, uretici_haritasi())

    # --- üreticiler -----------------------------------------------------------------------
    @app.get("/api/ureticiler")
    def ureticiler(ara: str = "", k: dict = Depends(oturum)):
        return [gr.uretici_ozeti(o) for o in reversed(sistem.uretici_ozetleri())
                if gr.uyar(ara, o.uretici.ad, o.uretici.tc, uretici_no_metni(o.uretici.no), o.uretici.telefon)]

    @app.post("/api/ureticiler", status_code=201)
    async def uretici_ekle(request: Request, k: dict = Depends(yetki("uretici_ekle"))):
        g = await govde(request)
        u = sistem.uretici_kaydet(g.get("tc"), g.get("ad"), g.get("telefon"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Üretici kaydı", f"{uretici_no_metni(u.no)} {u.ad}")
        return {"ureticiNo": uretici_no_metni(u.no)}

    @app.get("/api/ureticiler/{uno}")
    def uretici_detay(uno: str, k: dict = Depends(oturum)):
        # Muhasebe TC'yi tam görmez (KVKK, en az veri); kantar kimlik doğrular, yönetici her şeyi görür.
        return gr.uretici_dokumu(sistem.uretici_dokumu(no("U", uno)), tam_tc=k["rol"] in ("yonetici", "kantar"))

    # --- teslimatlar ----------------------------------------------------------------------
    @app.get("/api/teslimatlar")
    def teslimatlar(bas: str = "", bit: str = "", durum: str = "", sinif: str = "", ara: str = "",
                    k: dict = Depends(oturum)):
        u = uretici_haritasi()
        sonuc = []
        for t in reversed(sistem.teslimat_listesi(_tarih(bas, ""), _tarih(bit, ""))):
            # "bekleyen" süzgeçleri çekirdeğin durum sorularıdır; ekran DM-1'i kopyalamaz.
            if durum == "ODEME_BEKLIYOR":
                if not m02.odeme_bekliyor_mu(t):
                    continue
            elif durum == "SINIF_BEKLIYOR":
                if not m02.sinif_bekliyor_mu(t):
                    continue
            elif (durum and t.durum.value != durum) or (sinif and (t.sinif.value if t.sinif else "") != sinif):
                continue
            if gr.uyar(ara, u[t.uretici_no].ad, teslimat_no_metni(t.no), uretici_no_metni(t.uretici_no)):
                sonuc.append(gr.teslimat(t, u[t.uretici_no]))
            if len(sonuc) >= 1000:
                break
        return sonuc

    @app.post("/api/teslimatlar", status_code=201)
    async def tartim(request: Request, k: dict = Depends(yetki("tartim"))):
        g = await govde(request)
        tc = g.get("tc")
        if not tc and g.get("ureticiNo"):
            tc = sistem.uretici_dokumu(no("U", g["ureticiNo"])).uretici.tc
        t = sistem.teslimat_tart(tc, g.get("brut"), g.get("dara"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Tartım", f"{teslimat_no_metni(t.no)} net {para.agirlik_metni(t.net_kg)} kg")
        return {"teslimatNo": teslimat_no_metni(t.no)}

    @app.get("/api/teslimatlar/{tno}")
    def teslimat_detay(tno: str, k: dict = Depends(oturum)):
        n = no("T", tno)
        t, gecmis = sistem.teslimat_sorgula(n)
        odemeler = sistem.odemeler(n)
        u = sistem.uretici_dokumu(t.uretici_no).uretici
        return {**gr.teslimat(t, u),
                "islemler": [o.name for o in sistem.izinli_islemler(n)],  # DM-1: ekran tabloyu kopyalamaz
                "gecmis": [{"eskiNetKg": para.agirlik_metni(d.eski_net_kg), "yeniNetKg": para.agirlik_metni(d.yeni_net_kg),
                            "eskiBrut": para.agirlik_metni(d.eski_brut_kg), "eskiDara": para.agirlik_metni(d.eski_dara_kg),
                            "gerekce": d.gerekce, "kullanici": d.kullanici, "zaman": takvim.an_metni(d.zaman)} for d in gecmis],
                "odeme": gr.odeme(odemeler[-1]) if odemeler else None}

    @app.post("/api/teslimatlar/{tno}/sinif")
    async def sinif_ver(tno: str, request: Request, k: dict = Depends(yetki("sinif"))):
        g = await govde(request)
        t = sistem.sinif_ver(no("T", tno), g.get("sinif"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Sınıf verme", f"{tno}: {SINIF_AD[t.sinif.value] if t.sinif else 'Ret'}")
        return {"durum": t.durum.value}

    @app.post("/api/teslimatlar/{tno}/duzeltme")
    async def duzelt(tno: str, request: Request, k: dict = Depends(yetki("duzeltme"))):
        g = await govde(request)
        # Düzelten kişi oturumdaki kullanıcıdır (AC-26): elle yazılmaz.
        t = sistem.tartim_duzelt(no("T", tno), g.get("brut"), g.get("dara"), g.get("gerekce"),
                                 f"{k['adSoyad']} ({k['kullaniciAdi']})")
        kullanicilar.kaydet(k["kullaniciAdi"], "Tartım düzeltme", f"{tno}: yeni net {para.agirlik_metni(t.net_kg)} kg")
        return {"netKg": para.agirlik_metni(t.net_kg)}

    @app.post("/api/teslimatlar/{tno}/odeme", status_code=201)
    async def ode(tno: str, request: Request, k: dict = Depends(yetki("odeme"))):
        g = await govde(request)
        o = sistem.odeme_yap(no("T", tno), g.get("istekKimligi"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Ödeme", f"{odeme_no_metni(o.no)} / {tno}: {tl(para.para_metni(o.odenecek))}")
        return {"odemeNo": odeme_no_metni(o.no), "odenecek": para.para_metni(o.odenecek)}

    # --- ödemeler, avanslar, fiyatlar ---------------------------------------------------------
    @app.get("/api/odemeler")
    def odemeler(bas: str = "", bit: str = "", ara: str = "", k: dict = Depends(oturum)):
        u = uretici_haritasi()
        return [gr.odeme_satiri(o, t, u[t.uretici_no])
                for o, t in reversed(sistem.odeme_listesi(_tarih(bas, ""), _tarih(bit, "")))
                if gr.uyar(ara, u[t.uretici_no].ad, odeme_no_metni(o.no), teslimat_no_metni(t.no))][:1000]

    @app.get("/api/avanslar")
    def avanslar(bas: str = "", bit: str = "", ara: str = "", durum: str = "", k: dict = Depends(oturum)):
        u = uretici_haritasi()
        return [gr.avans(a, u[a.uretici_no]) for a in reversed(sistem.avans_listesi(_tarih(bas, ""), _tarih(bit, "")))
                if (not durum or (durum == "ACIK" and a.kalan > 0) or a.durum.value == durum)
                and gr.uyar(ara, u[a.uretici_no].ad, uretici_no_metni(a.uretici_no))][:1000]

    @app.post("/api/avanslar", status_code=201)
    async def avans_ver(request: Request, k: dict = Depends(yetki("avans"))):
        g = await govde(request)
        uno = g.get("ureticiNo") or ""
        acik = sistem.avans_ver(no("U", uno), g.get("tutar"), g.get("istekKimligi"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Avans", f"{uno.upper()}: {tl(g.get('tutar'))}")
        return {"acikAvans": para.para_metni(acik)}

    # --- alıcılar -----------------------------------------------------------------------------
    @app.get("/api/alicilar")
    def alicilar(ara: str = "", k: dict = Depends(oturum)):
        return [gr.alici_ozeti(o) for o in reversed(sistem.alici_ozetleri())
                if gr.uyar(ara, o.alici.ad, o.alici.telefon, gr.alici_no_metni(o.alici.no))]

    @app.post("/api/alicilar", status_code=201)
    async def alici_ekle(request: Request, k: dict = Depends(yetki("satis"))):
        g = await govde(request)
        a = sistem.alici_kaydet(g.get("ad"), g.get("telefon"))
        kullanicilar.kaydet(k["kullaniciAdi"], "Alıcı kaydı", f"{gr.alici_no_metni(a.no)} {a.ad}")
        return {"aliciNo": gr.alici_no_metni(a.no), "ad": a.ad}

    @app.get("/api/alicilar/{ano}")
    def alici_detay(ano: str, k: dict = Depends(oturum)):
        return gr.alici_dokumu(sistem.alici_dokumu(no("AL", ano)))

    # --- satışlar -----------------------------------------------------------------------------
    @app.get("/api/satislar")
    def satislar(bas: str = "", bit: str = "", ara: str = "", sinif: str = "", k: dict = Depends(oturum)):
        liste = sistem.satis_listesi(_tarih(bas, ""), _tarih(bit, ""))  # alıcılardan önce okunur: arada gelen kayıt eksik kalmaz
        a = {o.alici.no: o.alici for o in sistem.alici_ozetleri()}
        return [gr.satis(s, a[s.alici_no]) for s in reversed(liste)
                if (not sinif or s.sinif.value == sinif) and gr.uyar(ara, a[s.alici_no].ad, gr.satis_no_metni(s.no))]

    @app.post("/api/satislar", status_code=201)
    async def satis_yap(request: Request, k: dict = Depends(yetki("satis"))):
        g = await govde(request)
        ano = _no_coz("AL", str(g.get("aliciNo") or ""))
        s = sistem.satis_yap(ano, g.get("sinif"), g.get("kg"), g.get("birimFiyat"), g.get("istekKimligi"))
        v = gr.satis(s, sistem.alici_dokumu(ano).alici)
        kullanicilar.kaydet(k["kullaniciAdi"], "Satış",
                            f"{v['satisNo']} {v['alici']}: {SINIF_AD[v['sinif']]} {kg(v['kg'])}, {tl(v['tutar'])}")
        return v

    @app.get("/api/fiyatlar")
    def fiyatlar(k: dict = Depends(oturum)):
        return [gr.fiyat(f) for f in reversed(sistem.fiyat_gecmisi())][:400]

    @app.put("/api/fiyatlar/{tarih}")
    async def fiyat_gir(tarih: str, request: Request, k: dict = Depends(yetki("fiyat"))):
        g = await govde(request)
        s = sistem.fiyat_gir(tarih, {x: g.get(x) for x in ("BIRINCI", "IKINCI", "UCUNCU")})
        kullanicilar.kaydet(k["kullaniciAdi"], "Fiyat girişi",
                            f"{gun_tr(tarih)}: " + " / ".join(tl(para.para_metni(v)) for v in s.fiyatlar.values()))
        return {"tamam": True}

    # --- raporlar -----------------------------------------------------------------------------
    def rapor_verisi(bas: str, bit: str) -> dict:
        b = bugun()
        bit = _tarih(bit, b)
        bas = _tarih(bas, (date.fromisoformat(bit) - timedelta(days=29)).isoformat())
        if bas > bit:
            bas, bit = bit, bas
        return gr.rapor(sistem.donem_raporu(bas, bit))

    @app.get("/api/rapor")
    def rapor(bas: str = "", bit: str = "", k: dict = Depends(yetki("rapor"))):
        return rapor_verisi(bas, bit)

    # --- yazdırılabilir belgeler (fiş, makbuz, rapor) -------------------------------------------
    def belge(baslik: str, govde_html: str) -> HTMLResponse:
        return HTMLResponse(f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">
<title>{html.escape(baslik)}</title><link rel="stylesheet" href="/statik/belge.css"></head>
<body><div class="arac"><button onclick="window.print()">Yazdır / PDF olarak kaydet</button>
<button onclick="window.close()" class="ikincil">Kapat</button></div>
<main class="belge">{govde_html}</main></body></html>""")

    def ust_bilgi(baslik: str, numara: str, tarih: str) -> str:
        return f"""<header class="ust"><div><div class="kurum">Siirt Fıstığı Alım Merkezi</div>
<div class="kurum-alt">Fıstık Alım ve Üretici Ödeme Sistemi</div></div>
<div class="sag"><h1>{html.escape(baslik)}</h1><div>No: <strong>{html.escape(numara)}</strong></div>
<div>{html.escape(tarih)}</div></div></header>"""

    def belge_oturum(request: Request) -> dict:
        k = kullanicilar.oturum(request.cookies.get(CEREZ))
        if k is None:
            raise YetkiHatasi("OTURUM_YOK", "Belgeyi görmek için giriş yapın.", 401)
        return k

    @app.get("/belge/tartim-fisi/{tno}", response_class=HTMLResponse)
    def tartim_fisi(tno: str, k: dict = Depends(belge_oturum)):
        n = no("T", tno)
        t, _ = sistem.teslimat_sorgula(n)
        o = gr.teslimat(t, sistem.uretici_dokumu(t.uretici_no).uretici)
        e = html.escape
        fiyat = ("".join(f"<tr><td>{SINIF_AD[s]}</td><td class='s'>{tl(o['birimFiyatlar'][s])} / kg</td></tr>"
                         for s in ("BIRINCI", "IKINCI", "UCUNCU")) if o["birimFiyatlar"]
                 else "<tr><td colspan=2>Tartım anında geçerli fiyat yoktu.</td></tr>")
        icerik = ust_bilgi("Tartım Fişi", teslimat_no_metni(n), zaman(o["tartimZamani"])) + f"""
<section><h2>Üretici</h2><table class="bilgi">
<tr><td>Üretici no</td><td>{e(o['ureticiNo'])}</td></tr><tr><td>Ad soyad</td><td>{e(o['ureticiAd'])}</td></tr>
<tr><td>TC kimlik no</td><td>{e(o['tc'])}</td></tr></table></section>
<section><h2>Tartım</h2><table class="bilgi">
<tr><td>Brüt</td><td class="s">{kg(para.agirlik_metni(t.brut_kg))}</td></tr>
<tr><td>Dara</td><td class="s">{kg(para.agirlik_metni(t.dara_kg))}</td></tr>
<tr class="toplam"><td>Net</td><td class="s">{kg(para.agirlik_metni(t.net_kg))}</td></tr>
<tr><td>Durum</td><td class="s">{DURUM_AD[t.durum.value]}{' · ' + SINIF_AD[t.sinif.value] if t.sinif else ''}</td></tr>
</table></section>
<section><h2>Tartım anında dondurulan birim fiyatlar</h2><table class="bilgi">{fiyat}</table></section>
<p class="not">Bu fiş ödeme belgesi değildir. Ödeme, kalite sınıfı verildikten sonra yapılır.</p>
<div class="imza"><div>Teslim eden<br><span>{e(o['ureticiAd'])}</span></div><div>Kantar görevlisi<br><span>{e(k['adSoyad'])}</span></div></div>"""
        return belge(f"Tartım fişi {teslimat_no_metni(n)}", icerik)

    @app.get("/belge/odeme-makbuzu/{tno}", response_class=HTMLResponse)
    def odeme_makbuzu(tno: str, k: dict = Depends(belge_oturum)):
        n = no("T", tno)
        od = sistem.odemeler(n)
        if not od:
            raise YetkiHatasi("ODEME_YOK", "Bu teslimat henüz ödenmedi.", 404)
        x = od[-1]
        t, _ = sistem.teslimat_sorgula(n)
        o = gr.teslimat(t, sistem.uretici_dokumu(t.uretici_no).uretici)
        e = html.escape
        p = para.para_metni
        kesinti_yuzde = gr.yuzde(sistem.kurallar()["kesinti_orani"])
        icerik = ust_bilgi("Ödeme Makbuzu", odeme_no_metni(x.no), zaman(takvim.an_metni(x.zaman))) + f"""
<section><h2>Üretici</h2><table class="bilgi">
<tr><td>Üretici no</td><td>{e(o['ureticiNo'])}</td></tr><tr><td>Ad soyad</td><td>{e(o['ureticiAd'])}</td></tr>
<tr><td>TC kimlik no</td><td>{e(o['tc'])}</td></tr></table></section>
<section><h2>Teslimat {teslimat_no_metni(n)}</h2><table class="bilgi">
<tr><td>Tartım zamanı</td><td class="s">{zaman(o['tartimZamani'])}</td></tr>
<tr><td>Net ağırlık</td><td class="s">{kg(para.agirlik_metni(t.net_kg))}</td></tr>
<tr><td>Kalite sınıfı</td><td class="s">{SINIF_AD[t.sinif.value] if t.sinif else '—'}</td></tr>
<tr><td>Birim fiyat</td><td class="s">{tl(o['birimFiyatlar'][t.sinif.value]) + ' / kg' if t.sinif and o['birimFiyatlar'] else '—'}</td></tr>
</table></section>
<section><h2>Hesap dökümü</h2><table class="bilgi dokum">
<tr><td>Teslimat değeri</td><td class="s">{tl(p(x.deger))}</td></tr>
<tr><td>Kesinti (%{kesinti_yuzde})</td><td class="s">− {tl(p(x.kesinti))}</td></tr>
<tr class="ara"><td>Hak ediş</td><td class="s">{tl(p(x.hak_edis))}</td></tr>
<tr><td>Avanstan düşülen</td><td class="s">− {tl(p(x.dusulen_avans))}</td></tr>
<tr class="toplam"><td>Ödenen tutar</td><td class="s">{tl(p(x.odenecek))}</td></tr></table></section>
<div class="imza"><div>Teslim alan<br><span>{e(o['ureticiAd'])}</span></div><div>Ödemeyi yapan<br><span>{e(k['adSoyad'])}</span></div></div>"""
        return belge(f"Ödeme makbuzu {odeme_no_metni(x.no)}", icerik)

    @app.get("/belge/rapor", response_class=HTMLResponse)
    def rapor_belgesi(bas: str = "", bit: str = "", k: dict = Depends(belge_oturum)):
        if k["rol"] not in YETKILER["rapor"]:
            raise YetkiHatasi("YETKI_YOK", "Rapor yetkiniz yok.", 403)
        r = rapor_verisi(bas, bit)
        e = html.escape
        gunler = "".join(f"<tr><td>{gun_tr(g['gun'])}</td><td class='s'>{g['teslimat']}</td><td class='s'>{kg(g['kg'])}</td>"
                         f"<td class='s'>{tl(g['odenen'])}</td></tr>" for g in r["gunluk"] if g["teslimat"] or g["odenen"] != "0.00")
        siniflar = "".join(f"<tr><td>{SINIF_AD[s['sinif']]}</td><td class='s'>{s['adet']}</td><td class='s'>{kg(s['kg'])}</td>"
                           f"<td class='s'>{tl(s['deger'])}</td></tr>" for s in r["siniflar"])
        ureticiler = "".join(f"<tr><td>{e(u['ureticiNo'])}</td><td>{e(u['ad'])}</td><td class='s'>{u['teslimat']}</td>"
                             f"<td class='s'>{kg(u['kg'])}</td><td class='s'>{tl(u['odenen'])}</td></tr>" for u in r["ureticiler"])
        od = r["odeme"]
        icerik = ust_bilgi("Dönem Raporu", f"{gun_tr(r['bas'])} – {gun_tr(r['bit'])}", f"Hazırlayan: {k['adSoyad']}") + f"""
<section><h2>Özet</h2><table class="bilgi">
<tr><td>Teslimat sayısı</td><td class="s">{r['teslimatSayisi']}</td></tr>
<tr><td>Alınan ürün (reddedilenler hariç)</td><td class="s">{kg(r['toplamKg'])}</td></tr>
<tr><td>Reddedilen</td><td class="s">{r['reddedilen']['adet']} teslimat · {kg(r['reddedilen']['kg'])}</td></tr>
<tr><td>Sınıflandırma bekleyen</td><td class="s">{r['siniflandirmaBekleyen']['adet']} teslimat · {kg(r['siniflandirmaBekleyen']['kg'])}</td></tr>
<tr><td>Verilen avans</td><td class="s">{r['avans']['adet']} adet · {tl(r['avans']['tutar'])}</td></tr>
<tr><td>Depodan satış</td><td class="s">{r['satis']['adet']} satış · {kg(r['satis']['kg'])} · {tl(r['satis']['tutar'])}</td></tr></table></section>
<section><h2>Ödemeler ({od['adet']} adet)</h2><table class="bilgi dokum">
<tr><td>Toplam değer</td><td class="s">{tl(od['deger'])}</td></tr><tr><td>Kesinti</td><td class="s">− {tl(od['kesinti'])}</td></tr>
<tr class="ara"><td>Hak ediş</td><td class="s">{tl(od['hakEdis'])}</td></tr><tr><td>Avanstan düşülen</td><td class="s">− {tl(od['dusulenAvans'])}</td></tr>
<tr class="toplam"><td>Ödenen</td><td class="s">{tl(od['odenecek'])}</td></tr></table></section>
<section><h2>Sınıflara göre</h2><table class="liste"><tr><th>Sınıf</th><th class="s">Teslimat</th><th class="s">Net</th><th class="s">Değer</th></tr>{siniflar}</table></section>
<section><h2>Günlere göre</h2><table class="liste"><tr><th>Gün</th><th class="s">Teslimat</th><th class="s">Net</th><th class="s">Ödenen</th></tr>{gunler or '<tr><td colspan=4>Bu dönemde hareket yok.</td></tr>'}</table></section>
<section><h2>Üreticilere göre</h2><table class="liste"><tr><th>No</th><th>Ad</th><th class="s">Teslimat</th><th class="s">Net</th><th class="s">Ödenen</th></tr>{ureticiler or '<tr><td colspan=5>Bu dönemde hareket yok.</td></tr>'}</table></section>"""
        return belge("Dönem raporu", icerik)

    # --- statik dosyalar -------------------------------------------------------------------------
    app.mount("/statik", StaticFiles(directory=STATIK), name="statik")

    @app.get("/", include_in_schema=False)
    def ana():
        return Response((STATIK / "index.html").read_bytes(), media_type="text/html; charset=utf-8",
                        headers={"Cache-Control": "no-store"})

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon():
        return RedirectResponse("/statik/simge.svg")

    return app
