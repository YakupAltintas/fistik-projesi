"""K-04 Kalıcılık — merkezin Depo portunun SQLite gerçekleştirmesi (ADR-003).

Gizlediği karar: verinin hangi veritabanında, nasıl tutulduğu.
  * Para ve ağırlık METİN olarak saklanır (SQLite REAL = float; ADR-006).
  * Her iş birimi kendi bağlantısını açar (FastAPI istekleri iş parçacığı
    havuzunda çalışır; bağlantılar iş parçacıkları arasında paylaşılmaz).
  * Yazan iş birimi `BEGIN IMMEDIATE` ile başlar: veritabanının yazma kilidini
    en başta alır, böylece iki yazan iş birimi (ör. iki eşzamanlı ödeme) asla
    iç içe geçmez (ADR-004). Okuyan iş birimi WAL sayesinde yazanı beklemez.
  * Benzersizlik kısıtları: üretici TC'si (INV-10), teslimat başına tek ödeme
    (INV-02), üretici başına avans istek kimliği, satış istek kimliği,
    alıcı adı (INV-13).
KVKK notu: TC kimlik no veritabanında saklanır (sorgu için gerekli); dosya
depoya eklenmez (.gitignore) ve API cevaplarında TC döndürülmez.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal
from typing import Iterator

from fistik.merkez import takvim
from fistik.merkez.alici import Alici, ad_anahtari
from fistik.merkez.avans import Avans, AvansDurumu
from fistik.merkez.fiyat import FiyatSurumu
from fistik.merkez.kalite import KaliteSinifi
from fistik.merkez.odeme import Odeme
from fistik.merkez.portlar import BenzersizlikIhlali
from fistik.merkez.satis import Satis
from fistik.merkez.teslimat import Duzeltme, Teslimat, TeslimatDurumu
from fistik.merkez.uretici import Uretici

_DURUMLAR = ", ".join(f"'{d.value}'" for d in TeslimatDurumu)
_SINIFLAR = ", ".join(f"'{s.value}'" for s in KaliteSinifi)
_AVANS_DURUMLARI = ", ".join(f"'{d.value}'" for d in AvansDurumu)

SEMA = f"""
CREATE TABLE IF NOT EXISTS uretici (
    id            INTEGER PRIMARY KEY,
    tc            TEXT NOT NULL UNIQUE,
    ad            TEXT NOT NULL,
    telefon       TEXT NOT NULL,
    kayit_zamani  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fiyat_surumu (
    id                     INTEGER PRIMARY KEY,
    tarih                  TEXT NOT NULL,
    birinci                TEXT NOT NULL,
    ikinci                 TEXT NOT NULL,
    ucuncu                 TEXT NOT NULL,
    gecerlilik_baslangici  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS fiyat_surumu_tarih ON fiyat_surumu (tarih, gecerlilik_baslangici, id);
CREATE TABLE IF NOT EXISTS teslimat (
    id             INTEGER PRIMARY KEY,
    uretici_id     INTEGER NOT NULL REFERENCES uretici (id),
    brut_kg        TEXT NOT NULL,
    dara_kg        TEXT NOT NULL,
    net_kg         TEXT NOT NULL,
    durum          TEXT NOT NULL CHECK (durum IN ({_DURUMLAR})),
    sinif          TEXT CHECK (sinif IS NULL OR sinif IN ({_SINIFLAR})),
    fiyat_birinci  TEXT,
    fiyat_ikinci   TEXT,
    fiyat_ucuncu   TEXT,
    deger          TEXT,
    tartim_zamani  TEXT NOT NULL,
    tartim_gunu    TEXT NOT NULL,
    CHECK (sinif IS NULL OR durum IN ('SINIFLANDIRILDI', 'ODENDI'))
);
CREATE INDEX IF NOT EXISTS teslimat_uretici ON teslimat (uretici_id, tartim_zamani, id);
CREATE INDEX IF NOT EXISTS teslimat_gun ON teslimat (tartim_gunu);
CREATE TABLE IF NOT EXISTS duzeltme (
    id           INTEGER PRIMARY KEY,
    teslimat_id  INTEGER NOT NULL REFERENCES teslimat (id),
    eski_brut    TEXT NOT NULL,
    eski_dara    TEXT NOT NULL,
    eski_net     TEXT NOT NULL,
    yeni_brut    TEXT NOT NULL,
    yeni_dara    TEXT NOT NULL,
    yeni_net     TEXT NOT NULL,
    gerekce      TEXT NOT NULL,
    kullanici    TEXT NOT NULL,
    zaman        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS duzeltme_teslimat ON duzeltme (teslimat_id, id);
CREATE TABLE IF NOT EXISTS stok (
    sinif  TEXT PRIMARY KEY CHECK (sinif IN ({_SINIFLAR})),
    kg     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS avans (
    id                  INTEGER PRIMARY KEY,
    uretici_id          INTEGER NOT NULL REFERENCES uretici (id),
    tutar               TEXT NOT NULL,
    kalan               TEXT NOT NULL,
    durum               TEXT NOT NULL CHECK (durum IN ({_AVANS_DURUMLARI})),
    istek_kimligi       TEXT NOT NULL,
    zaman               TEXT NOT NULL,
    acik_avans_sonrasi  TEXT NOT NULL,
    UNIQUE (uretici_id, istek_kimligi)
);
CREATE INDEX IF NOT EXISTS avans_uretici ON avans (uretici_id, id);
CREATE TABLE IF NOT EXISTS odeme (
    id             INTEGER PRIMARY KEY,
    teslimat_id    INTEGER NOT NULL UNIQUE REFERENCES teslimat (id),
    istek_kimligi  TEXT NOT NULL,
    deger          TEXT NOT NULL,
    kesinti        TEXT NOT NULL,
    hak_edis       TEXT NOT NULL,
    dusulen_avans  TEXT NOT NULL,
    odenecek       TEXT NOT NULL,
    zaman          TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS alici (
    id            INTEGER PRIMARY KEY,
    ad            TEXT NOT NULL,
    anahtar       TEXT NOT NULL UNIQUE,
    telefon       TEXT NOT NULL,
    kayit_zamani  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS satis (
    id             INTEGER PRIMARY KEY,
    alici_id       INTEGER NOT NULL REFERENCES alici (id),
    sinif          TEXT NOT NULL CHECK (sinif IN ({_SINIFLAR})),
    kg             TEXT NOT NULL,
    birim_fiyat    TEXT NOT NULL,
    tutar          TEXT NOT NULL,
    istek_kimligi  TEXT NOT NULL UNIQUE,
    zaman          TEXT NOT NULL
);
"""

_TABLOLAR = ("satis", "alici", "odeme", "avans", "stok", "duzeltme", "teslimat", "fiyat_surumu", "uretici")


def _d(metin: str | None) -> Decimal | None:
    return Decimal(metin) if metin is not None else None


def _m(d: Decimal | None) -> str | None:
    return format(d, "f") if d is not None else None


def _an(metin: str) -> datetime:
    return datetime.fromisoformat(metin)


def _an_m(an: datetime) -> str:
    return takvim.siralama_anahtari(an)


class SqliteIsBirimi:
    def __init__(self, conn: sqlite3.Connection):
        self.c = conn

    def _yaz(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        try:
            return self.c.execute(sql, params)
        except sqlite3.IntegrityError as e:
            if "UNIQUE" in str(e):
                raise BenzersizlikIhlali(str(e)) from e
            raise

    # --- Üretici --------------------------------------------------------------
    def uretici_ekle(self, tc: str, ad: str, telefon: str, kayit_zamani: datetime) -> int:
        cur = self._yaz("INSERT INTO uretici (tc, ad, telefon, kayit_zamani) VALUES (?, ?, ?, ?)",
                        (tc, ad, telefon, _an_m(kayit_zamani)))
        return int(cur.lastrowid)

    @staticmethod
    def _uretici(r) -> Uretici | None:
        return Uretici(r[0], r[1], r[2], r[3]) if r else None

    def uretici_tc_ile(self, tc: str) -> Uretici | None:
        return self._uretici(self.c.execute(
            "SELECT id, tc, ad, telefon FROM uretici WHERE tc = ?", (tc,)).fetchone())

    def uretici_no_ile(self, uretici_no: int) -> Uretici | None:
        return self._uretici(self.c.execute(
            "SELECT id, tc, ad, telefon FROM uretici WHERE id = ?", (uretici_no,)).fetchone())

    # --- Fiyat ----------------------------------------------------------------
    def fiyat_surumu_ekle(self, tarih: date, fiyatlar: dict[KaliteSinifi, Decimal],
                          gecerlilik_baslangici: datetime) -> int:
        cur = self._yaz(
            "INSERT INTO fiyat_surumu (tarih, birinci, ikinci, ucuncu, gecerlilik_baslangici) "
            "VALUES (?, ?, ?, ?, ?)",
            (tarih.isoformat(), _m(fiyatlar[KaliteSinifi.BIRINCI]), _m(fiyatlar[KaliteSinifi.IKINCI]),
             _m(fiyatlar[KaliteSinifi.UCUNCU]), _an_m(gecerlilik_baslangici)))
        return int(cur.lastrowid)

    def fiyat_surumleri(self, tarih: date) -> list[FiyatSurumu]:
        satirlar = self.c.execute(
            "SELECT id, tarih, birinci, ikinci, ucuncu, gecerlilik_baslangici FROM fiyat_surumu "
            "WHERE tarih = ? ORDER BY gecerlilik_baslangici, id", (tarih.isoformat(),)).fetchall()
        return [FiyatSurumu(r[0], date.fromisoformat(r[1]),
                            {KaliteSinifi.BIRINCI: Decimal(r[2]), KaliteSinifi.IKINCI: Decimal(r[3]),
                             KaliteSinifi.UCUNCU: Decimal(r[4])}, _an(r[5]))
                for r in satirlar]

    # --- Teslimat -------------------------------------------------------------
    _T_ALANLAR = ("id, uretici_id, brut_kg, dara_kg, net_kg, durum, sinif, fiyat_birinci, "
                  "fiyat_ikinci, fiyat_ucuncu, deger, tartim_zamani")

    @staticmethod
    def _teslimat(r) -> Teslimat:
        fiyatlar = None
        if r[7] is not None:
            fiyatlar = {KaliteSinifi.BIRINCI: Decimal(r[7]), KaliteSinifi.IKINCI: Decimal(r[8]),
                        KaliteSinifi.UCUNCU: Decimal(r[9])}
        return Teslimat(no=r[0], uretici_no=r[1], brut_kg=Decimal(r[2]), dara_kg=Decimal(r[3]),
                        net_kg=Decimal(r[4]), durum=TeslimatDurumu(r[5]),
                        sinif=KaliteSinifi(r[6]) if r[6] is not None else None,
                        birim_fiyatlar=fiyatlar, deger=_d(r[10]), tartim_zamani=_an(r[11]))

    @staticmethod
    def _t_degerler(t: Teslimat) -> tuple:
        f = t.birim_fiyatlar
        return (t.uretici_no, _m(t.brut_kg), _m(t.dara_kg), _m(t.net_kg), t.durum.value,
                t.sinif.value if t.sinif else None,
                _m(f[KaliteSinifi.BIRINCI]) if f else None, _m(f[KaliteSinifi.IKINCI]) if f else None,
                _m(f[KaliteSinifi.UCUNCU]) if f else None, _m(t.deger),
                _an_m(t.tartim_zamani), t.tartim_gunu.isoformat())

    def teslimat_ekle(self, t: Teslimat) -> int:
        cur = self._yaz(
            "INSERT INTO teslimat (uretici_id, brut_kg, dara_kg, net_kg, durum, sinif, fiyat_birinci, "
            "fiyat_ikinci, fiyat_ucuncu, deger, tartim_zamani, tartim_gunu) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", self._t_degerler(t))
        return int(cur.lastrowid)

    def teslimat_getir(self, teslimat_no: int) -> Teslimat | None:
        r = self.c.execute(f"SELECT {self._T_ALANLAR} FROM teslimat WHERE id = ?",
                           (teslimat_no,)).fetchone()
        return self._teslimat(r) if r else None

    def teslimat_guncelle(self, t: Teslimat) -> None:
        self._yaz(
            "UPDATE teslimat SET uretici_id = ?, brut_kg = ?, dara_kg = ?, net_kg = ?, durum = ?, "
            "sinif = ?, fiyat_birinci = ?, fiyat_ikinci = ?, fiyat_ucuncu = ?, deger = ?, "
            "tartim_zamani = ?, tartim_gunu = ? WHERE id = ?", self._t_degerler(t) + (t.no,))

    def teslimatlar_uretici(self, uretici_no: int, gun: date | None) -> list[Teslimat]:
        sql = f"SELECT {self._T_ALANLAR} FROM teslimat WHERE uretici_id = ?"
        params: tuple = (uretici_no,)
        if gun is not None:
            sql += " AND tartim_gunu = ?"
            params += (gun.isoformat(),)
        sql += " ORDER BY tartim_zamani, id"
        return [self._teslimat(r) for r in self.c.execute(sql, params).fetchall()]

    def fiyatsiz_teslimatlar(self, gun: date) -> list[Teslimat]:
        return [self._teslimat(r) for r in self.c.execute(
            f"SELECT {self._T_ALANLAR} FROM teslimat WHERE tartim_gunu = ? AND fiyat_birinci IS NULL "
            "ORDER BY tartim_zamani, id", (gun.isoformat(),)).fetchall()]

    def duzeltme_ekle(self, d: Duzeltme) -> None:
        self._yaz(
            "INSERT INTO duzeltme (teslimat_id, eski_brut, eski_dara, eski_net, yeni_brut, yeni_dara, "
            "yeni_net, gerekce, kullanici, zaman) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (d.teslimat_no, _m(d.eski_brut_kg), _m(d.eski_dara_kg), _m(d.eski_net_kg),
             _m(d.yeni_brut_kg), _m(d.yeni_dara_kg), _m(d.yeni_net_kg), d.gerekce, d.kullanici,
             _an_m(d.zaman)))

    def duzeltmeler(self, teslimat_no: int) -> list[Duzeltme]:
        return [Duzeltme(r[0], Decimal(r[1]), Decimal(r[2]), Decimal(r[3]), Decimal(r[4]),
                         Decimal(r[5]), Decimal(r[6]), r[7], r[8], _an(r[9]))
                for r in self.c.execute(
                    "SELECT teslimat_id, eski_brut, eski_dara, eski_net, yeni_brut, yeni_dara, yeni_net, "
                    "gerekce, kullanici, zaman FROM duzeltme WHERE teslimat_id = ? ORDER BY id",
                    (teslimat_no,)).fetchall()]

    # --- Stok -----------------------------------------------------------------
    def stok_oku(self) -> dict[KaliteSinifi, Decimal]:
        return {KaliteSinifi(r[0]): Decimal(r[1])
                for r in self.c.execute("SELECT sinif, kg FROM stok").fetchall()}

    def stok_yaz(self, sinif: KaliteSinifi, kg: Decimal) -> None:
        self._yaz("INSERT INTO stok (sinif, kg) VALUES (?, ?) "
                  "ON CONFLICT (sinif) DO UPDATE SET kg = excluded.kg", (sinif.value, _m(kg)))

    # --- Avans ----------------------------------------------------------------
    _A_ALANLAR = "id, uretici_id, tutar, kalan, durum, istek_kimligi, zaman, acik_avans_sonrasi"

    @staticmethod
    def _avans(r) -> Avans:
        return Avans(r[0], r[1], Decimal(r[2]), Decimal(r[3]), AvansDurumu(r[4]), r[5], _an(r[6]),
                     Decimal(r[7]))

    def avans_ekle(self, a: Avans) -> int:
        cur = self._yaz(
            f"INSERT INTO avans ({self._A_ALANLAR.split(', ', 1)[1]}) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (a.uretici_no, _m(a.tutar), _m(a.kalan), a.durum.value, a.istek_kimligi, _an_m(a.zaman),
             _m(a.acik_avans_sonrasi)))
        return int(cur.lastrowid)

    def avans_istek_ile(self, uretici_no: int, istek_kimligi: str) -> Avans | None:
        r = self.c.execute(f"SELECT {self._A_ALANLAR} FROM avans WHERE uretici_id = ? AND istek_kimligi = ?",
                           (uretici_no, istek_kimligi)).fetchone()
        return self._avans(r) if r else None

    def acik_avanslar(self, uretici_no: int) -> list[Avans]:
        return [self._avans(r) for r in self.c.execute(
            f"SELECT {self._A_ALANLAR} FROM avans WHERE uretici_id = ? AND durum <> 'KAPANDI' ORDER BY id",
            (uretici_no,)).fetchall()]

    def avans_guncelle(self, a: Avans) -> None:
        self._yaz("UPDATE avans SET kalan = ?, durum = ? WHERE id = ?", (_m(a.kalan), a.durum.value, a.no))

    # --- Ödeme ----------------------------------------------------------------
    def odeme_ekle(self, o: Odeme) -> int:
        cur = self._yaz(
            "INSERT INTO odeme (teslimat_id, istek_kimligi, deger, kesinti, hak_edis, dusulen_avans, "
            "odenecek, zaman) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (o.teslimat_no, o.istek_kimligi, _m(o.deger), _m(o.kesinti), _m(o.hak_edis),
             _m(o.dusulen_avans), _m(o.odenecek), _an_m(o.zaman)))
        return int(cur.lastrowid)

    def odemeler(self, teslimat_no: int) -> list[Odeme]:
        return [Odeme(r[0], r[1], r[2], Decimal(r[3]), Decimal(r[4]), Decimal(r[5]), Decimal(r[6]),
                      Decimal(r[7]), _an(r[8]))
                for r in self.c.execute(
                    "SELECT id, teslimat_id, istek_kimligi, deger, kesinti, hak_edis, dusulen_avans, "
                    "odenecek, zaman FROM odeme WHERE teslimat_id = ? ORDER BY id",
                    (teslimat_no,)).fetchall()]

    # --- Alıcı ----------------------------------------------------------------
    def alici_ekle(self, ad: str, anahtar: str, telefon: str, kayit_zamani: datetime) -> int:
        cur = self._yaz("INSERT INTO alici (ad, anahtar, telefon, kayit_zamani) VALUES (?, ?, ?, ?)",
                        (ad, anahtar, telefon, _an_m(kayit_zamani)))
        return int(cur.lastrowid)

    def alici_no_ile(self, alici_no: int) -> Alici | None:
        r = self.c.execute("SELECT id, ad, telefon FROM alici WHERE id = ?", (alici_no,)).fetchone()
        return Alici(*r) if r else None

    # --- Satış ----------------------------------------------------------------
    _S_ALANLAR = "id, alici_id, sinif, kg, birim_fiyat, tutar, istek_kimligi, zaman"

    @staticmethod
    def _satis(r) -> Satis:
        return Satis(r[0], r[1], KaliteSinifi(r[2]), Decimal(r[3]), Decimal(r[4]), Decimal(r[5]), r[6], _an(r[7]))

    def satis_ekle(self, s: Satis) -> int:
        cur = self._yaz(
            "INSERT INTO satis (alici_id, sinif, kg, birim_fiyat, tutar, istek_kimligi, zaman) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (s.alici_no, s.sinif.value, _m(s.kg), _m(s.birim_fiyat), _m(s.tutar), s.istek_kimligi, _an_m(s.zaman)))
        return int(cur.lastrowid)

    def satis_istek_ile(self, istek_kimligi: str) -> Satis | None:
        r = self.c.execute(f"SELECT {self._S_ALANLAR} FROM satis WHERE istek_kimligi = ?",
                           (istek_kimligi,)).fetchone()
        return self._satis(r) if r else None

    # --- M-09 Raporlama: yalnızca okuma ------------------------------------------
    def ureticiler(self) -> list[Uretici]:
        return [self._uretici(r) for r in self.c.execute(
            "SELECT id, tc, ad, telefon FROM uretici ORDER BY id").fetchall()]

    def tum_teslimatlar(self) -> list[Teslimat]:
        return [self._teslimat(r) for r in self.c.execute(
            f"SELECT {self._T_ALANLAR} FROM teslimat ORDER BY tartim_zamani, id").fetchall()]

    def tum_avanslar(self) -> list[Avans]:
        return [self._avans(r) for r in self.c.execute(
            f"SELECT {self._A_ALANLAR} FROM avans ORDER BY id").fetchall()]

    def tum_odemeler(self) -> list[Odeme]:
        return [Odeme(r[0], r[1], r[2], Decimal(r[3]), Decimal(r[4]), Decimal(r[5]), Decimal(r[6]),
                      Decimal(r[7]), _an(r[8]))
                for r in self.c.execute(
                    "SELECT id, teslimat_id, istek_kimligi, deger, kesinti, hak_edis, dusulen_avans, "
                    "odenecek, zaman FROM odeme ORDER BY id").fetchall()]

    def alicilar(self) -> list[Alici]:
        return [Alici(*r) for r in self.c.execute("SELECT id, ad, telefon FROM alici ORDER BY id").fetchall()]

    def tum_satislar(self) -> list[Satis]:
        return [self._satis(r) for r in self.c.execute(
            f"SELECT {self._S_ALANLAR} FROM satis ORDER BY id").fetchall()]

    def tum_fiyat_surumleri(self) -> list[FiyatSurumu]:
        satirlar = self.c.execute(
            "SELECT id, tarih, birinci, ikinci, ucuncu, gecerlilik_baslangici FROM fiyat_surumu "
            "ORDER BY tarih, gecerlilik_baslangici, id").fetchall()
        return [FiyatSurumu(r[0], date.fromisoformat(r[1]),
                            {KaliteSinifi.BIRINCI: Decimal(r[2]), KaliteSinifi.IKINCI: Decimal(r[3]),
                             KaliteSinifi.UCUNCU: Decimal(r[4])}, _an(r[5]))
                for r in satirlar]

    # --- Test kancası ---------------------------------------------------------
    def hepsini_sil(self) -> None:
        for tablo in _TABLOLAR:
            self.c.execute(f"DELETE FROM {tablo}")


# --- Eski satış biçimi (ADR-009): ilk sürümde alıcı, satış satırında metin olarak duruyordu ---
def _tablo_kolonlari(conn: sqlite3.Connection, tablo: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({tablo})")}


def _eski_satislari_ayir(conn: sqlite3.Connection) -> None:
    """Eski tabloyu kenara alır; SEMA yenisini kurar."""
    if "alici" in _tablo_kolonlari(conn, "satis"):
        conn.execute("ALTER TABLE satis RENAME TO satis_eski")


def _eski_satislari_bagla(conn: sqlite3.Connection) -> None:
    """Her adı bir alıcı kaydına bağlayıp satışları taşır; ya hepsi ya hiçbiri. Yarıda kalırsa
    satis_eski durur ve sonraki açılışta yeniden denenir."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        if _tablo_kolonlari(conn, "satis_eski"):
            for r in conn.execute("SELECT id, alici, sinif, kg, birim_fiyat, tutar, istek_kimligi, zaman "
                                  "FROM satis_eski ORDER BY id").fetchall():
                ad, anahtar = " ".join(r[1].split()), ad_anahtari(r[1])
                conn.execute("INSERT INTO alici (ad, anahtar, telefon, kayit_zamani) VALUES (?, ?, '', ?) "
                             "ON CONFLICT (anahtar) DO NOTHING", (ad, anahtar, r[7]))
                alici_id = conn.execute("SELECT id FROM alici WHERE anahtar = ?", (anahtar,)).fetchone()[0]
                conn.execute("INSERT INTO satis (id, alici_id, sinif, kg, birim_fiyat, tutar, istek_kimligi, zaman) "
                             "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (r[0], alici_id) + r[2:])
            conn.execute("DROP TABLE satis_eski")
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


class SqliteDepo:
    def __init__(self, yol: str, bekleme_sn: int = 30):
        self.yol = yol
        self.bekleme_sn = bekleme_sn
        klasor = os.path.dirname(os.path.abspath(yol))
        os.makedirs(klasor, exist_ok=True)
        conn = self._baglan()
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            _eski_satislari_ayir(conn)
            conn.executescript(SEMA)
            _eski_satislari_bagla(conn)
        finally:
            conn.close()

    def _baglan(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.yol, timeout=self.bekleme_sn, isolation_level=None)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def islem(self, yazma: bool = True) -> Iterator[SqliteIsBirimi]:
        conn = self._baglan()
        try:
            conn.execute("BEGIN IMMEDIATE" if yazma else "BEGIN")
            try:
                yield SqliteIsBirimi(conn)
            except BaseException:
                conn.execute("ROLLBACK")
                raise
            else:
                conn.execute("COMMIT")
        finally:
            conn.close()
