"""K-01 API — arayüz sözleşmesi taslağı (docs/12 §4) için FastAPI bağdaştırıcısı.

Gizlediği karar: dış dünyaya verilen sözün biçimi (adresler, alan adları,
HTTP kodları, sayıların metin gösterimi). İş kuralı İÇERMEZ: isteği çevirir,
kullanım durumunu çağırır, sonucu sözleşmedeki biçime çevirir (11 §2 kural 1).

  * İstek gövdeleri Pydantic'e bırakılmaz: ham JSON, sayılar float'a dönüşmeden
    (parse_float=Decimal) okunur ve alanlar metin olarak merkeze verilir;
    doğrulama ve hata kodları merkezdedir.
  * Para "186000.00" (2 basamak), ağırlık "500.0" (1 basamak) METİN olarak döner.
  * Hata gövdesi: {"hata": KOD, "mesaj": ...}. HTTP: 201 oluşturma, 200 diğer
    başarı, 404 bulunamadı, 409 durum/çakışma, 422 geçersiz girdi.
  * Numaralar opak metindir (ör. "U000001", "T000001", "O000001").
  * Senkron kullanım durumları iş parçacığı havuzunda çalıştırılır.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal
from typing import Any, Callable

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from fistik.merkez import para, takvim
from fistik.merkez.fiyat import FiyatSurumu
from fistik.merkez.hatalar import HataTuru, IsHatasi
from fistik.merkez.kalite import KaliteSinifi
from fistik.merkez.kullanim import FistikSistemi
from fistik.merkez.odeme import Odeme
from fistik.merkez.stok import toplam as stok_toplami
from fistik.merkez.teslimat import Duzeltme, Teslimat

from .saat import AyarlanabilirSaat

HTTP_KODLARI = {
    HataTuru.GECERSIZ_GIRDI: 422,
    HataTuru.BULUNAMADI: 404,
    HataTuru.CAKISMA: 409,
}


# --- Numara biçimi (opak) ------------------------------------------------------
def _no_metni(onek: str, no: int) -> str:
    return f"{onek}{no:06d}"


def _no_coz(onek: str, metin: str) -> int | None:
    """Yalnızca kanonik biçim kabul edilir ('T000001'); değilse None (-> 404)."""
    m = re.fullmatch(rf"{onek}([0-9]{{6,18}})", metin)
    if not m:
        return None
    no = int(m.group(1))
    return no if _no_metni(onek, no) == metin else None


def uretici_no_metni(no: int) -> str:
    return _no_metni("U", no)


def teslimat_no_metni(no: int) -> str:
    return _no_metni("T", no)


def odeme_no_metni(no: int) -> str:
    return _no_metni("O", no)


# --- İstek gövdesi -------------------------------------------------------------
async def _govde(request: Request) -> dict[str, Any]:
    """Ham JSON nesnesi; okunamazsa ya da nesne değilse boş sözlük
    (VARSAYIM: alanlar eksik sayılır -> ZORUNLU_ALAN_EKSIK)."""
    ham = await request.body()
    if not ham.strip():
        return {}
    try:
        veri = json.loads(ham, parse_float=Decimal)
    except (ValueError, UnicodeDecodeError):
        return {}
    return veri if isinstance(veri, dict) else {}


def _metin(deger: Any) -> Any:
    """JSON değerini merkezin beklediği metne çevirir; float asla oluşmaz.

    VARSAYIM: Sözleşme metin istese de sayı olarak gönderilen değerler
    (ör. 500.0) ondalık olarak, kayıpsız metne çevrilip kabul edilir.
    """
    if deger is None or isinstance(deger, str):
        return deger
    if isinstance(deger, bool):
        return "true" if deger else "false"
    if isinstance(deger, (int, Decimal)):
        return format(Decimal(deger), "f")
    return json.dumps(deger, default=str)


# --- Cevap biçimleri -------------------------------------------------------------
def _fiyatlar_gorunumu(f: dict[KaliteSinifi, Decimal] | None) -> dict[str, str] | None:
    if f is None:
        return None
    return {s.value: para.para_metni(f[s]) for s in KaliteSinifi}


def _para_ya_da_null(d: Decimal | None) -> str | None:
    return para.para_metni(d) if d is not None else None


def _gecmis_gorunumu(d: Duzeltme) -> dict[str, Any]:
    return {
        "eskiNetKg": para.agirlik_metni(d.eski_net_kg),
        "yeniNetKg": para.agirlik_metni(d.yeni_net_kg),
        "gerekce": d.gerekce,
        "kullanici": d.kullanici,
        "zaman": takvim.an_metni(d.zaman),
    }


def teslimat_gorunumu(t: Teslimat, gecmis: list[Duzeltme]) -> dict[str, Any]:
    return {
        "teslimatNo": teslimat_no_metni(t.no),
        "ureticiNo": uretici_no_metni(t.uretici_no),
        "durum": t.durum.value,
        "sinif": t.sinif.value if t.sinif else None,
        "brutKg": para.agirlik_metni(t.brut_kg),
        "daraKg": para.agirlik_metni(t.dara_kg),
        "netKg": para.agirlik_metni(t.net_kg),
        "birimFiyatlar": _fiyatlar_gorunumu(t.birim_fiyatlar),
        "deger": _para_ya_da_null(t.deger),
        "tartimZamani": takvim.an_metni(t.tartim_zamani),
        "gecmis": [_gecmis_gorunumu(d) for d in gecmis],
    }


def odeme_gorunumu(o: Odeme) -> dict[str, Any]:
    return {
        "odemeNo": odeme_no_metni(o.no),
        "teslimatNo": teslimat_no_metni(o.teslimat_no),
        "deger": para.para_metni(o.deger),
        "kesinti": para.para_metni(o.kesinti),
        "hakEdis": para.para_metni(o.hak_edis),
        "dusulenAvans": para.para_metni(o.dusulen_avans),
        "odenecek": para.para_metni(o.odenecek),
        "zaman": takvim.an_metni(o.zaman),
    }


def fiyat_gorunumu(s: FiyatSurumu) -> dict[str, Any]:
    return {
        "tarih": s.tarih.isoformat(),
        "fiyatlar": _fiyatlar_gorunumu(s.fiyatlar),
        "gecerlilikBaslangici": takvim.an_metni(s.gecerlilik_baslangici),
    }


def _hata(kod: str, mesaj: str, durum: int) -> JSONResponse:
    return JSONResponse({"hata": kod, "mesaj": mesaj}, status_code=durum)


# --- Uygulama ----------------------------------------------------------------------
def uygulama_olustur(sistem: FistikSistemi, test_saati: AyarlanabilirSaat | None = None) -> FastAPI:
    """test_saati verilirse test kancaları (/_test/...) açılır; verilmezse yoktur (404)."""
    app = FastAPI(title="Siirt Fıstığı Alım ve Üretici Ödeme Sistemi",
                  description="Arayüz sözleşmesi TASLAĞI (docs/12-c4-ve-arayuz.md §4)")

    @app.exception_handler(IsHatasi)
    async def _is_hatasi(_: Request, e: IsHatasi) -> JSONResponse:
        return _hata(e.kod, e.mesaj, HTTP_KODLARI[e.tur])

    @app.exception_handler(StarletteHTTPException)
    async def _http_hatasi(_: Request, e: StarletteHTTPException) -> JSONResponse:
        # VARSAYIM: sözleşmede olmayan adres/yöntem hataları için genel kodlar
        kod = {404: "BULUNAMADI", 405: "YONTEM_DESTEKLENMIYOR"}.get(e.status_code, "HTTP_HATASI")
        return _hata(kod, str(e.detail), e.status_code)

    @app.exception_handler(RequestValidationError)
    async def _dogrulama_hatasi(_: Request, e: RequestValidationError) -> JSONResponse:
        return _hata("ZORUNLU_ALAN_EKSIK", "istek okunamadı", 422)

    @app.exception_handler(Exception)
    async def _beklenmeyen(_: Request, e: Exception) -> JSONResponse:
        return _hata("SUNUCU_HATASI", "beklenmeyen hata", 500)

    async def calistir(is_: Callable[..., Any], *args: Any) -> Any:
        return await run_in_threadpool(is_, *args)

    # --- Üretici ---------------------------------------------------------------
    @app.post("/ureticiler", status_code=201)
    async def uretici_kaydet(request: Request):
        g = await _govde(request)
        u = await calistir(sistem.uretici_kaydet, _metin(g.get("tcKimlikNo")),
                           _metin(g.get("ad")), _metin(g.get("telefon")))
        return JSONResponse({"ureticiNo": uretici_no_metni(u.no)}, status_code=201)

    @app.get("/ureticiler")
    async def uretici_sorgula(tc: str | None = None):
        u, acik = await calistir(sistem.uretici_sorgula, tc)
        return {"ureticiNo": uretici_no_metni(u.no), "ad": u.ad, "telefon": u.telefon,
                "acikAvans": para.para_metni(acik)}

    @app.get("/ureticiler/{uretici_no}/teslimatlar")
    async def uretici_teslimatlari(uretici_no: str, tarih: str | None = None):
        liste = await calistir(sistem.uretici_teslimatlari, _no_coz("U", uretici_no), tarih)
        return [teslimat_gorunumu(t, g) for t, g in liste]

    @app.post("/ureticiler/{uretici_no}/avanslar", status_code=201)
    async def avans_ver(uretici_no: str, request: Request):
        g = await _govde(request)
        acik = await calistir(sistem.avans_ver, _no_coz("U", uretici_no),
                              _metin(g.get("tutar")), _metin(g.get("istekKimligi")))
        return JSONResponse({"acikAvans": para.para_metni(acik)}, status_code=201)

    # --- Teslimat --------------------------------------------------------------
    @app.post("/teslimatlar", status_code=201)
    async def teslimat_tart(request: Request):
        g = await _govde(request)
        t = await calistir(sistem.teslimat_tart, _metin(g.get("tcKimlikNo")),
                           _metin(g.get("brutKg")), _metin(g.get("daraKg")))
        return JSONResponse({"teslimatNo": teslimat_no_metni(t.no), "durum": t.durum.value,
                             "netKg": para.agirlik_metni(t.net_kg),
                             "birimFiyatlar": _fiyatlar_gorunumu(t.birim_fiyatlar)}, status_code=201)

    @app.get("/teslimatlar/{teslimat_no}")
    async def teslimat_getir(teslimat_no: str):
        t, g = await calistir(sistem.teslimat_sorgula, _no_coz("T", teslimat_no))
        return teslimat_gorunumu(t, g)

    @app.post("/teslimatlar/{teslimat_no}/siniflandirma")
    async def sinif_ver(teslimat_no: str, request: Request):
        g = await _govde(request)
        t = await calistir(sistem.sinif_ver, _no_coz("T", teslimat_no), _metin(g.get("sinif")))
        return {"durum": t.durum.value, "sinif": t.sinif.value if t.sinif else None,
                "deger": _para_ya_da_null(t.deger)}

    @app.post("/teslimatlar/{teslimat_no}/duzeltme")
    async def tartim_duzelt(teslimat_no: str, request: Request):
        g = await _govde(request)
        t = await calistir(sistem.tartim_duzelt, _no_coz("T", teslimat_no), _metin(g.get("brutKg")),
                           _metin(g.get("daraKg")), _metin(g.get("gerekce")), _metin(g.get("kullanici")))
        return {"netKg": para.agirlik_metni(t.net_kg), "deger": _para_ya_da_null(t.deger)}

    @app.post("/teslimatlar/{teslimat_no}/odeme", status_code=201)
    async def odeme_yap(teslimat_no: str, request: Request):
        g = await _govde(request)
        o = await calistir(sistem.odeme_yap, _no_coz("T", teslimat_no), _metin(g.get("istekKimligi")))
        return JSONResponse(odeme_gorunumu(o), status_code=201)

    @app.get("/teslimatlar/{teslimat_no}/odemeler")
    async def odemeler(teslimat_no: str):
        liste = await calistir(sistem.odemeler, _no_coz("T", teslimat_no))
        return [odeme_gorunumu(o) for o in liste]

    # --- Fiyat -----------------------------------------------------------------
    @app.put("/fiyatlar/{tarih}")
    async def fiyat_gir(tarih: str, request: Request):
        g = await _govde(request)
        s = await calistir(sistem.fiyat_gir, tarih, {k: _metin(v) for k, v in g.items()})
        return fiyat_gorunumu(s)

    @app.get("/fiyatlar/{tarih}")
    async def fiyat_getir(tarih: str):
        s = await calistir(sistem.fiyat_getir, tarih)
        return fiyat_gorunumu(s)

    # --- Stok ------------------------------------------------------------------
    @app.get("/stok")
    async def stok_getir():
        durum = await calistir(sistem.stok)
        cevap = {s.value: para.agirlik_metni(durum[s]) for s in KaliteSinifi}
        cevap["TOPLAM"] = para.agirlik_metni(stok_toplami(durum))
        return cevap

    # --- Test kancaları (yalnızca test modunda) --------------------------------
    if test_saati is not None:
        @app.post("/_test/sifirla")
        async def test_sifirla():
            await calistir(sistem.sifirla)
            test_saati.ayarla(None)  # VARSAYIM: sıfırlama saati de gerçek saate döndürür
            return {"sifirlandi": True}

        @app.put("/_test/saat")
        async def test_saat(request: Request):
            g = await _govde(request)
            an = takvim.an_coz(g.get("zaman"))
            if an is None:
                return _hata("GECERSIZ_ZAMAN", "zaman ISO 8601 biçiminde olmalı", 422)
            test_saati.ayarla(an)
            return {"zaman": takvim.an_metni(an)}

    return app
