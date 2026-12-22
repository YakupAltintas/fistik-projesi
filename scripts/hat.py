"""Doğrulama hattı (Hafta 12): her değişiklikte aynı sırayla, aynı kapılarla.

GitHub Actions (.github/workflows/dogrulama.yml) bu betiği çağırır; yerelde de aynı
komutla koşulur. Böylece "CI'da geçti ama bende geçmiyor" farkı olmaz.

Aşamalar (H12: derleme → birim → kara kutu kabul → test dosyası kapısı → bağımlılık):
  1. derleme         src/ içindeki her dosya derleniyor mu?
  2. birim           tests/birim (agent'ın beyaz kutu testleri)
  3. kabul           tests/kabul, yalıtılmış sunucuyla (scripts/kabul_kos.py)
  4. atlama kapısı   atlanan test sayısı bilinen sayıyı (9) geçmemeli: sessiz "skip" bir
                     test kandırma belirtisidir (H11-S23)
  5. test kapısı     tests/kabul dosyaları kabul_ozetleri.sha256 ile aynı mı? Değiştiyse
                     insan onayı (--onay) olmadan hat KIRMIZI (H12-S25)
  6. bağımlılık      her bağımlılık doğrulanmış paket listesinde mi? (slopsquatting, H15)
  7. mutasyon        yalnızca --gece ile; yalnızca RAPOR eder, eşik kapısı değildir (Goodhart)

Kullanım:
  python scripts/hat.py                         # 1–6
  python scripts/hat.py --gece                  # 1–7
  python scripts/hat.py --onay "Ad: gerekçe"    # test dosyası değişikliğini insan onaylar
Kayıt: hat_kayitlari/AAAA-AA-GG_SSDDSS.md (CI kaydı = sürecin kanıtı, H11-S27)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
BILINEN_ATLAMA = 9  # müşteri kararı bekleyen "?" hücreleri; docs/13 §4, docs/16 §6
OZET_DOSYASI = os.path.join(KOK, "tests", "kabul_ozetleri.sha256")
PAKET_LISTESI = os.path.join(KOK, "scripts", "dogrulanmis_paketler.txt")


class Hat:
    def __init__(self) -> None:
        self.satirlar: list[tuple[str, str, float, str]] = []

    def kos(self, ad: str, islev) -> bool:
        print(f"\n=== {ad} ===", flush=True)
        t0 = time.time()
        try:
            basarili, ayrinti = islev()
        except Exception as e:  # hat kendisi bozulursa da kırmızı
            basarili, ayrinti = False, f"istisna: {e!r}"
        sure = time.time() - t0
        self.satirlar.append((ad, "GEÇTİ" if basarili else "KALDI", sure, ayrinti))
        print(f"--> {'GEÇTİ' if basarili else 'KALDI'} ({sure:.1f} sn) {ayrinti}", flush=True)
        return basarili


def _komut(args: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=KOK, **kw)


def derleme():
    p = _komut([PY, "-m", "compileall", "-q", "src"])
    return p.returncode == 0, ""


def birim():
    p = _komut([PY, "-m", "pytest", "tests/birim", "-q", "-p", "no:cacheprovider"],
               capture_output=True, text=True, encoding="utf-8", errors="replace")
    son = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    print(p.stdout[-2000:])
    return p.returncode == 0, son


def kabul(junit: str):
    p = _komut([PY, os.path.join("scripts", "kabul_kos.py"), "-q", "tests/kabul",
                f"--junitxml={junit}"])
    return p.returncode == 0, _junit_ozet(junit)


def _junit_sayilar(junit: str) -> dict[str, int]:
    if not os.path.exists(junit):
        return {}
    kok = ET.parse(junit).getroot()
    ts = kok if kok.tag == "testsuite" else kok.find("testsuite")
    return {k: int(ts.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}


def _junit_ozet(junit: str) -> str:
    s = _junit_sayilar(junit)
    if not s:
        return "junit kaydı yok"
    gecen = s["tests"] - s["failures"] - s["errors"] - s["skipped"]
    return f"{s['tests']} test: {gecen} geçti, {s['failures'] + s['errors']} kaldı, {s['skipped']} atlandı"


def atlama_kapisi(junit: str):
    s = _junit_sayilar(junit)
    if not s:
        return False, "junit kaydı yok"
    return s["skipped"] <= BILINEN_ATLAMA, f"atlanan {s['skipped']} / izin verilen {BILINEN_ATLAMA}"


def _sha256(yol: str) -> str:
    with open(yol, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def test_dosyasi_kapisi(onay: str | None):
    beklenen = {}
    with open(OZET_DOSYASI, encoding="utf-8") as f:
        for satir in f:
            if satir.strip():
                ozet, yol = satir.split(maxsplit=1)
                beklenen[yol.strip().lstrip("*")] = ozet
    simdiki = {}
    for ad in os.listdir(os.path.join(KOK, "tests", "kabul")):
        if ad.endswith(".py"):
            simdiki[f"tests/kabul/{ad}"] = _sha256(os.path.join(KOK, "tests", "kabul", ad))
    for yol in beklenen:
        if not yol.startswith("tests/kabul/") and os.path.exists(os.path.join(KOK, yol)):
            simdiki[yol] = _sha256(os.path.join(KOK, yol))
    degisen = sorted(y for y in simdiki if beklenen.get(y) != simdiki[y])
    silinen = sorted(y for y in beklenen if y not in simdiki)
    if not degisen and not silinen:
        return True, f"{len(beklenen)} dosya özetle aynı"
    liste = ", ".join(degisen + [f"{y} (silindi)" for y in silinen])
    if onay:
        return True, f"DEĞİŞTİ ama insan onayladı ({onay}): {liste}"
    return False, (f"Test dosyası değişti: {liste}. İnsan onayı gerekli: "
                   f"inceleyip `--onay \"Ad: gerekçe\"` ile koşun, sonra özetleri yenileyin")


def bagimlilik():
    izinli = {}
    with open(PAKET_LISTESI, encoding="utf-8") as f:
        for satir in f:
            satir = satir.split("#")[0].strip()
            if satir:
                izinli[satir.split()[0].lower()] = satir
    eksik = []
    for dosya in ("requirements.txt", "requirements-test.txt"):
        with open(os.path.join(KOK, dosya), encoding="utf-8") as f:
            for satir in f:
                satir = satir.split("#")[0].strip()
                if not satir:
                    continue
                ad = re.split(r"[<>=!~\[ ]", satir, maxsplit=1)[0].lower()
                if ad not in izinli:
                    eksik.append(f"{ad} ({dosya})")
    p = _komut([PY, "-m", "pip", "check"], capture_output=True, text=True)
    if eksik:
        return False, "doğrulanmamış paket: " + ", ".join(eksik)
    return p.returncode == 0, f"{len(izinli)} doğrulanmış paket; pip check: {p.stdout.strip()[:80]}"


def mutasyon(kayit_klasoru: str):
    rapor = os.path.join(kayit_klasoru, "mutasyon_son.md")
    p = _komut([PY, os.path.join("scripts", "mutasyon.py"), "-j", "4", "--rapor", rapor],
               capture_output=True, text=True, encoding="utf-8", errors="replace")
    son = [s for s in p.stdout.splitlines() if "Skor" in s]
    return True, (son[-1].strip() if son else "skor okunamadı") + " (yalnızca rapor; kapı değil)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gece", action="store_true", help="mutasyon aşamasını da koş")
    ap.add_argument("--onay", help="test dosyası değişikliğine insan onayı: 'Ad: gerekçe'")
    a = ap.parse_args()

    kayitlar = os.path.join(KOK, "hat_kayitlari")
    os.makedirs(kayitlar, exist_ok=True)
    baslangic = dt.datetime.now()
    hat = Hat()
    with tempfile.TemporaryDirectory(prefix="fistik_hat_") as gecici:
        junit = os.path.join(gecici, "kabul.xml")
        sirali = [
            ("1 Derleme", derleme),
            ("2 Birim testleri", birim),
            ("3 Kara kutu kabul testleri", lambda: kabul(junit)),
            ("4 Atlama kapısı", lambda: atlama_kapisi(junit)),
            ("5 Test dosyası kapısı", lambda: test_dosyasi_kapisi(a.onay)),
            ("6 Bağımlılık denetimi", bagimlilik),
        ]
        if a.gece:
            sirali.append(("7 Mutasyon (gece)", lambda: mutasyon(kayitlar)))
        hepsi = True
        for ad, islev in sirali:
            hepsi = hat.kos(ad, islev) and hepsi

    dosya = os.path.join(kayitlar, baslangic.strftime("%Y-%m-%d_%H%M%S") + ".md")
    with open(dosya, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# Hat kaydı {baslangic:%Y-%m-%d %H:%M:%S}\n\n")
        f.write(f"Sonuç: **{'YEŞİL' if hepsi else 'KIRMIZI'}** · Python {sys.version.split()[0]}\n\n")
        f.write("| Aşama | Sonuç | Süre (sn) | Ayrıntı |\n|---|---|---|---|\n")
        for ad, sonuc, sure, ayrinti in hat.satirlar:
            f.write(f"| {ad} | {sonuc} | {sure:.1f} | {ayrinti.replace('|', '/')} |\n")
    print(f"\nHAT {'YEŞİL' if hepsi else 'KIRMIZI'} · kayıt: {os.path.relpath(dosya, KOK)}")
    return 0 if hepsi else 1


if __name__ == "__main__":
    sys.exit(main())
