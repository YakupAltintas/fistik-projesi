"""Kullanıcılar, roller, oturumlar ve işlem günlüğü (otomasyon.db).

Bu bilgiler ürünün (fistik.db) parçası değildir: yalnızca yönetim panelinin kimin
hangi ekranı kullanabileceğini ve kimin ne yaptığını tutar.

  * Şifreler PBKDF2-SHA256 (240.000 tur, kullanıcıya özel tuz) ile saklanır; düz metin yok.
  * Oturum belirteci tarayıcıda HttpOnly çerezde durur; veritabanında yalnızca SHA-256 özeti.
  * Art arda 5 hatalı girişte kullanıcı adı 5 dakika kilitlenir.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Iterator

ROLLER = {
    "yonetici": "Yönetici",
    "kantar": "Kantar görevlisi",
    "muhasebe": "Muhasebe",
}

# Hangi rol hangi işlemi yapabilir. Görüntüleme her rolde açıktır.
YETKILER = {
    "uretici_ekle": {"yonetici", "kantar"},
    "tartim": {"yonetici", "kantar"},
    "sinif": {"yonetici", "kantar"},
    "duzeltme": {"yonetici", "kantar"},
    "odeme": {"yonetici", "muhasebe"},
    "avans": {"yonetici", "muhasebe"},
    "satis": {"yonetici", "muhasebe"},
    "fiyat": {"yonetici"},
    "rapor": {"yonetici", "muhasebe"},
    "kullanici": {"yonetici"},
    "gunluk": {"yonetici"},
}

OTURUM_SURESI = timedelta(hours=12)
TUR = 240_000
_KILIT_ESIGI = 5
_KILIT_SURESI = 300  # saniye

_SEMA = """
CREATE TABLE IF NOT EXISTS kullanici (
    kullanici_adi  TEXT PRIMARY KEY,
    ad_soyad       TEXT NOT NULL,
    rol            TEXT NOT NULL,
    tuz            BLOB NOT NULL,
    ozet           BLOB NOT NULL,
    aktif          INTEGER NOT NULL DEFAULT 1,
    olusturma      TEXT NOT NULL,
    son_giris      TEXT
);
CREATE TABLE IF NOT EXISTS oturum (
    belirtec_ozeti  TEXT PRIMARY KEY,
    kullanici_adi   TEXT NOT NULL REFERENCES kullanici (kullanici_adi),
    bitis           TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS gunluk (
    id             INTEGER PRIMARY KEY,
    zaman          TEXT NOT NULL,
    kullanici_adi  TEXT NOT NULL,
    islem          TEXT NOT NULL,
    ayrinti        TEXT NOT NULL
);
"""


class YetkiHatasi(Exception):
    def __init__(self, kod: str, mesaj: str, durum: int):
        super().__init__(mesaj)
        self.kod, self.mesaj, self.durum = kod, mesaj, durum


def _simdi() -> datetime:
    return datetime.now(timezone.utc)


def _sifre_ozeti(sifre: str, tuz: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", sifre.encode("utf-8"), tuz, TUR)


def _belirtec_ozeti(belirtec: str) -> str:
    return hashlib.sha256(belirtec.encode("utf-8")).hexdigest()


class KullaniciDeposu:
    def __init__(self, yol: str):
        self.yol = yol
        self._kilit = threading.Lock()
        self._hatalar: dict[str, list[float]] = {}
        with self._baglanti() as c:
            c.executescript(_SEMA)

    @contextmanager
    def _baglanti(self) -> Iterator[sqlite3.Connection]:
        c = sqlite3.connect(self.yol, timeout=30)
        c.row_factory = sqlite3.Row
        try:
            with c:
                yield c
        finally:
            c.close()

    # --- kurulum ---------------------------------------------------------------
    def kurulum_gerekli(self) -> bool:
        with self._baglanti() as c:
            return c.execute("SELECT COUNT(*) FROM kullanici").fetchone()[0] == 0

    # --- kullanıcı yönetimi -----------------------------------------------------
    @staticmethod
    def _dogrula(kullanici_adi: str, ad_soyad: str, rol: str, sifre: str | None) -> None:
        if not kullanici_adi or not kullanici_adi.replace(".", "").replace("_", "").isalnum():
            raise YetkiHatasi("GECERSIZ_KULLANICI_ADI", "Kullanıcı adı harf, rakam, nokta ya da alt çizgiden oluşmalı.", 422)
        if not ad_soyad.strip():
            raise YetkiHatasi("ZORUNLU_ALAN_EKSIK", "Ad soyad zorunlu.", 422)
        if rol not in ROLLER:
            raise YetkiHatasi("GECERSIZ_ROL", "Geçersiz rol.", 422)
        if sifre is not None and len(sifre) < 8:
            raise YetkiHatasi("ZAYIF_SIFRE", "Şifre en az 8 karakter olmalı.", 422)

    def ekle(self, kullanici_adi: str, ad_soyad: str, rol: str, sifre: str) -> None:
        kullanici_adi = kullanici_adi.strip().lower()
        self._dogrula(kullanici_adi, ad_soyad, rol, sifre)
        tuz = secrets.token_bytes(16)
        try:
            with self._baglanti() as c:
                c.execute("INSERT INTO kullanici (kullanici_adi, ad_soyad, rol, tuz, ozet, olusturma) VALUES (?,?,?,?,?,?)",
                          (kullanici_adi, ad_soyad.strip(), rol, tuz, _sifre_ozeti(sifre, tuz), _simdi().isoformat()))
        except sqlite3.IntegrityError:
            raise YetkiHatasi("KULLANICI_ZATEN_VAR", "Bu kullanıcı adı zaten kullanılıyor.", 409) from None

    def guncelle(self, kullanici_adi: str, *, rol: str | None = None, aktif: bool | None = None,
                 sifre: str | None = None, ad_soyad: str | None = None) -> None:
        with self._baglanti() as c:
            k = c.execute("SELECT * FROM kullanici WHERE kullanici_adi=?", (kullanici_adi,)).fetchone()
            if k is None:
                raise YetkiHatasi("KULLANICI_BULUNAMADI", "Kullanıcı bulunamadı.", 404)
            yeni_rol = rol if rol is not None else k["rol"]
            yeni_aktif = int(aktif) if aktif is not None else k["aktif"]
            self._dogrula(kullanici_adi, ad_soyad if ad_soyad is not None else k["ad_soyad"], yeni_rol, sifre)
            # Son etkin yöneticiyi kaybetmek sistemi yönetilemez bırakır.
            if k["rol"] == "yonetici" and (yeni_rol != "yonetici" or not yeni_aktif):
                kalan = c.execute("SELECT COUNT(*) FROM kullanici WHERE rol='yonetici' AND aktif=1 AND kullanici_adi<>?",
                                  (kullanici_adi,)).fetchone()[0]
                if kalan == 0:
                    raise YetkiHatasi("SON_YONETICI", "Sistemde en az bir etkin yönetici kalmalı.", 409)
            c.execute("UPDATE kullanici SET rol=?, aktif=? WHERE kullanici_adi=?", (yeni_rol, yeni_aktif, kullanici_adi))
            if ad_soyad is not None:
                c.execute("UPDATE kullanici SET ad_soyad=? WHERE kullanici_adi=?", (ad_soyad.strip(), kullanici_adi))
            if sifre is not None:
                tuz = secrets.token_bytes(16)
                c.execute("UPDATE kullanici SET tuz=?, ozet=? WHERE kullanici_adi=?", (tuz, _sifre_ozeti(sifre, tuz), kullanici_adi))
            if not yeni_aktif or sifre is not None:
                c.execute("DELETE FROM oturum WHERE kullanici_adi=?", (kullanici_adi,))

    def liste(self) -> list[dict]:
        with self._baglanti() as c:
            return [{"kullaniciAdi": r["kullanici_adi"], "adSoyad": r["ad_soyad"], "rol": r["rol"],
                     "aktif": bool(r["aktif"]), "sonGiris": r["son_giris"]}
                    for r in c.execute("SELECT * FROM kullanici ORDER BY aktif DESC, kullanici_adi")]

    # --- giriş / oturum -----------------------------------------------------------
    def giris(self, kullanici_adi: str, sifre: str) -> str:
        kullanici_adi = (kullanici_adi or "").strip().lower()
        simdi = time.monotonic()
        with self._kilit:
            son = [t for t in self._hatalar.get(kullanici_adi, []) if simdi - t < _KILIT_SURESI]
            self._hatalar[kullanici_adi] = son
            if len(son) >= _KILIT_ESIGI:
                raise YetkiHatasi("GECICI_KILIT", "Çok fazla hatalı deneme. 5 dakika sonra yeniden deneyin.", 429)
        with self._baglanti() as c:
            k = c.execute("SELECT * FROM kullanici WHERE kullanici_adi=?", (kullanici_adi,)).fetchone()
            dogru = k is not None and hmac.compare_digest(_sifre_ozeti(sifre or "", k["tuz"]), k["ozet"])
            if not dogru or not k["aktif"]:
                with self._kilit:
                    self._hatalar.setdefault(kullanici_adi, []).append(simdi)
                if dogru and not k["aktif"]:
                    raise YetkiHatasi("HESAP_PASIF", "Bu hesap devre dışı bırakılmış.", 403)
                raise YetkiHatasi("HATALI_GIRIS", "Kullanıcı adı ya da şifre hatalı.", 401)
            with self._kilit:
                self._hatalar.pop(kullanici_adi, None)
            belirtec = secrets.token_urlsafe(32)
            c.execute("DELETE FROM oturum WHERE bitis < ?", (_simdi().isoformat(),))
            c.execute("INSERT INTO oturum VALUES (?,?,?)",
                      (_belirtec_ozeti(belirtec), kullanici_adi, (_simdi() + OTURUM_SURESI).isoformat()))
            c.execute("UPDATE kullanici SET son_giris=? WHERE kullanici_adi=?", (_simdi().isoformat(), kullanici_adi))
            return belirtec

    def oturum(self, belirtec: str | None) -> dict | None:
        if not belirtec:
            return None
        with self._baglanti() as c:
            r = c.execute("""SELECT k.* FROM oturum o JOIN kullanici k USING (kullanici_adi)
                             WHERE o.belirtec_ozeti=? AND o.bitis > ? AND k.aktif=1""",
                          (_belirtec_ozeti(belirtec), _simdi().isoformat())).fetchone()
        if r is None:
            return None
        return {"kullaniciAdi": r["kullanici_adi"], "adSoyad": r["ad_soyad"], "rol": r["rol"]}

    def cikis(self, belirtec: str | None) -> None:
        if belirtec:
            with self._baglanti() as c:
                c.execute("DELETE FROM oturum WHERE belirtec_ozeti=?", (_belirtec_ozeti(belirtec),))

    def sifre_degistir(self, kullanici_adi: str, eski: str, yeni: str) -> None:
        with self._baglanti() as c:
            k = c.execute("SELECT * FROM kullanici WHERE kullanici_adi=?", (kullanici_adi,)).fetchone()
        if k is None or not hmac.compare_digest(_sifre_ozeti(eski or "", k["tuz"]), k["ozet"]):
            raise YetkiHatasi("HATALI_SIFRE", "Mevcut şifre hatalı.", 422)
        self.guncelle(kullanici_adi, sifre=yeni)

    # --- işlem günlüğü ------------------------------------------------------------
    def kaydet(self, kullanici_adi: str, islem: str, ayrinti: str) -> None:
        with self._baglanti() as c:
            c.execute("INSERT INTO gunluk (zaman, kullanici_adi, islem, ayrinti) VALUES (?,?,?,?)",
                      (_simdi().isoformat(), kullanici_adi, islem, ayrinti))

    def gunluk(self, limit: int = 300) -> list[dict]:
        with self._baglanti() as c:
            return [{"zaman": r["zaman"], "kullaniciAdi": r["kullanici_adi"], "islem": r["islem"], "ayrinti": r["ayrinti"]}
                    for r in c.execute("SELECT * FROM gunluk ORDER BY id DESC LIMIT ?", (limit,))]
