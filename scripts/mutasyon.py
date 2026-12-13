"""Mutasyon testi: kara kutu kabul paketi hatalı sürümleri yakalıyor mu? (H11)

Neden mutmut değil? mutmut 3 alt süreçleri `fork` ile açar (Windows'ta yok) ve
testleri ürünle AYNI süreçte koşar. Bizim kabul paketimiz ise ürünü HTTP üzerinden,
dışarıdan sınar; gizli testler ve hocanın hatalı sürümleri de böyle çalışır.

Yöntem:
  1. `src/fistik/merkez/` altındaki dosyaların AST'sinde aşağıdaki işleçlerle
     tek noktalı değişiklikler (mutantlar) üretilir.
  2. Her mutant için kodun geçici bir kopyası alınır, yalnızca o değişiklik
     uygulanır, kopyadan kendi portunda / kendi veritabanıyla sunucu açılır
     ve kabul paketi `-x` ile koşulur.
  3. Bir test kalırsa mutant ÖLDÜ; hepsi geçerse YAŞADI. Sunucu açılmazsa
     (ör. sözdizimi bozuldu) mutant GEÇERSİZ sayılır.
Asıl `src/` klasörüne dokunulmaz.

Kullanım:
  python scripts/mutasyon.py --say                 # yalnızca mutant sayısı
  python scripts/mutasyon.py -j 4 --rapor r.md     # 4 paralel işçi
  python scripts/mutasyon.py --dosya para.py       # tek dosya
"""
from __future__ import annotations

import argparse
import ast
import copy
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MERKEZ = os.path.join(KOK, "src", "fistik", "merkez")
ATLANAN = {"__init__.py", "portlar.py", "hatalar.py"}  # yalnızca tanım içeren dosyalar

KARSILASTIRMA = {ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Lt: ast.LtE, ast.LtE: ast.Lt,
                 ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In}
ISLEM = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult}
AD_DEGISIMI = {"ROUND_HALF_UP": "ROUND_HALF_EVEN", "min": "max", "max": "min",
               "topla": "cikar", "cikar": "topla", "True": "False", "False": "True"}


@dataclass
class Mutant:
    no: int
    dosya: str
    satir: int
    tur: str
    aciklama: str
    kaynak: str
    sonuc: str = ""
    yakalayan: str = ""


def _sayi_metni_mi(s: str) -> bool:
    try:
        float(s)  # yalnızca biçim denetimi; hesapta kullanılmıyor
        return any(c.isdigit() for c in s)
    except ValueError:
        return False


def noktalar(agac: ast.AST):
    """(düğüm yolu, tür, açıklama, uygula) dörtlüleri üretir."""
    for dugum in ast.walk(agac):
        if isinstance(dugum, ast.Compare):
            for i, op in enumerate(dugum.ops):
                if type(op) in KARSILASTIRMA:
                    yeni = KARSILASTIRMA[type(op)]
                    yield dugum, "karşılaştırma", f"{type(op).__name__} -> {yeni.__name__}", \
                        (lambda d, i=i, yeni=yeni: d.ops.__setitem__(i, yeni()))
        elif isinstance(dugum, ast.BinOp) and type(dugum.op) in ISLEM:
            yeni = ISLEM[type(dugum.op)]
            yield dugum, "aritmetik", f"{type(dugum.op).__name__} -> {yeni.__name__}", \
                (lambda d, yeni=yeni: setattr(d, "op", yeni()))
        elif isinstance(dugum, ast.UnaryOp) and isinstance(dugum.op, ast.Not):
            yield dugum, "değil-kaldır", "not x -> x", None  # özel: üst düğümde değiştirilir
        elif isinstance(dugum, ast.Name) and dugum.id in AD_DEGISIMI:
            yield dugum, "ad", f"{dugum.id} -> {AD_DEGISIMI[dugum.id]}", \
                (lambda d: setattr(d, "id", AD_DEGISIMI[d.id]))
        elif isinstance(dugum, ast.Attribute) and dugum.attr in AD_DEGISIMI:
            yield dugum, "ad", f".{dugum.attr} -> .{AD_DEGISIMI[dugum.attr]}", \
                (lambda d: setattr(d, "attr", AD_DEGISIMI[d.attr]))
        elif isinstance(dugum, ast.Constant) and isinstance(dugum.value, str) and _sayi_metni_mi(dugum.value):
            yield dugum, "sabit", f'"{dugum.value}" -> "{dugum.value}1"', \
                (lambda d: setattr(d, "value", d.value + "1"))
        elif isinstance(dugum, ast.Constant) and type(dugum.value) is int:
            yield dugum, "sabit", f"{dugum.value} -> {dugum.value + 1}", \
                (lambda d: setattr(d, "value", d.value + 1))
        elif isinstance(dugum, ast.Raise):
            yield dugum, "raise-sil", "raise -> pass", None  # özel: üst düğümde değiştirilir


class _NotKaldir(ast.NodeTransformer):
    def __init__(self, hedef): self.hedef = hedef
    def visit_UnaryOp(self, d):
        self.generic_visit(d)
        return d.operand if d is self.hedef else d


class _RaiseSil(ast.NodeTransformer):
    def __init__(self, hedef): self.hedef = hedef
    def visit_Raise(self, d):
        return ast.Pass() if d is self.hedef else d


def mutantlari_uret(dosya_suzgeci: str | None) -> list[Mutant]:
    mutantlar: list[Mutant] = []
    for ad in sorted(os.listdir(MERKEZ)):
        if not ad.endswith(".py") or ad in ATLANAN or (dosya_suzgeci and ad != dosya_suzgeci):
            continue
        kaynak = open(os.path.join(MERKEZ, ad), encoding="utf-8").read()
        temel = ast.parse(kaynak)
        adaylar = list(noktalar(temel))
        for sira, (dugum, tur, aciklama, uygula) in enumerate(adaylar):
            agac = copy.deepcopy(temel)
            hedef = list(noktalar(agac))[sira][0]
            if isinstance(hedef, ast.UnaryOp) or isinstance(hedef, ast.Raise):
                if isinstance(hedef, ast.Raise) and dugum.lineno == 1:
                    continue
                agac = (_NotKaldir(hedef) if isinstance(hedef, ast.UnaryOp) else _RaiseSil(hedef)).visit(agac)
            else:
                # docstring içindeki sayılar ve __future__ gibi yerler mutasyona değmez
                uygula(hedef)
            ast.fix_missing_locations(agac)
            yeni = ast.unparse(agac)
            if yeni == ast.unparse(temel):
                continue
            mutantlar.append(Mutant(len(mutantlar) + 1, ad, getattr(dugum, "lineno", 0), tur, aciklama, yeni))
    return mutantlar


def _bos_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def kos(dosya: str | None, kaynak: str | None, zaman_asimi: int = 300) -> tuple[str, str]:
    """Kodun kopyasında (isteğe bağlı tek dosya değiştirilmiş) kabul paketini koşar."""
    with tempfile.TemporaryDirectory(prefix="fistik_mutant_") as gecici:
        shutil.copytree(os.path.join(KOK, "src"), os.path.join(gecici, "src"))
        if dosya:
            with open(os.path.join(gecici, "src", "fistik", "merkez", dosya), "w", encoding="utf-8") as f:
                f.write(kaynak)
        port = _bos_port()
        ortam = dict(os.environ, FISTIK_TEST_MODU="1", FISTIK_DB=os.path.join(gecici, "m.db"))
        sunucu = subprocess.Popen([sys.executable, "-m", "uvicorn", "fistik.uygulama:app", "--app-dir",
                                   os.path.join(gecici, "src"), "--port", str(port), "--log-level", "error"],
                                  env=ortam, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/stok", timeout=1)
                    break
                except OSError:
                    if sunucu.poll() is not None:
                        return "GEÇERSİZ", "sunucu açılmadı"
                    time.sleep(0.5)
            else:
                return "GEÇERSİZ", "sunucu cevap vermedi"
            try:
                p = subprocess.run([sys.executable, "-m", "pytest", "tests/kabul", "-x", "-q", "-p",
                                    "no:cacheprovider", "--no-header", "-rf"],
                                   cwd=KOK, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", timeout=zaman_asimi,
                                   env=dict(os.environ, FISTIK_SUT_URL=f"http://127.0.0.1:{port}", FISTIK_KANCALAR_ZORUNLU="1",
                                            PYTHONIOENCODING="utf-8", HYPOTHESIS_STORAGE_DIRECTORY=gecici))
            except subprocess.TimeoutExpired:
                return "ÖLDÜ", "zaman aşımı"
            kalan = [s[7:].split(" - ")[0] for s in p.stdout.splitlines() if s.startswith("FAILED")]
            if p.returncode == 0:
                return "YAŞADI", ""
            if p.returncode == 1:
                return "ÖLDÜ", kalan[0] if kalan else "?"
            return "GEÇERSİZ", f"pytest çıkış {p.returncode}"
        finally:
            sunucu.kill()
            sunucu.wait()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", type=int, default=4, help="paralel işçi sayısı")
    ap.add_argument("--dosya", help="yalnızca bu merkez dosyası (ör. para.py)")
    ap.add_argument("--say", action="store_true", help="yalnızca mutantları say")
    ap.add_argument("--rapor", help="Markdown rapor dosyası")
    a = ap.parse_args()

    mutantlar = mutantlari_uret(a.dosya)
    print(f"{len(mutantlar)} mutant üretildi.")
    if a.say:
        for m in mutantlar:
            print(f"  #{m.no:3d} {m.dosya}:{m.satir} [{m.tur}] {m.aciklama}")
        return 0

    sonuc, neden = kos(None, None)
    print(f"Temel sürüm (mutantsız): {sonuc} {neden}")
    if sonuc != "YAŞADI":
        print("Temel sürüm paketi geçmiyor; mutasyon testi anlamsız olur.")
        return 2

    def calistir(m: Mutant) -> Mutant:
        m.sonuc, m.yakalayan = kos(m.dosya, m.kaynak)
        print(f"#{m.no:3d} {m.sonuc:8s} {m.dosya}:{m.satir} [{m.tur}] {m.aciklama}  {m.yakalayan}", flush=True)
        return m

    with ThreadPoolExecutor(max_workers=a.j) as havuz:
        bitenler = list(havuz.map(calistir, mutantlar))

    oldu = sum(m.sonuc == "ÖLDÜ" for m in bitenler)
    yasadi = [m for m in bitenler if m.sonuc == "YAŞADI"]
    gecersiz = sum(m.sonuc == "GEÇERSİZ" for m in bitenler)
    gecerli = oldu + len(yasadi)
    skor = 100 * oldu / gecerli if gecerli else 0
    print(f"\nÖldü {oldu} · Yaşadı {len(yasadi)} · Geçersiz {gecersiz} · Skor %{skor:.1f}")

    if a.rapor:
        with open(a.rapor, "w", encoding="utf-8") as f:
            f.write("# Mutasyon testi sonucu\n\n")
            f.write(f"Öldü **{oldu}** · Yaşadı **{len(yasadi)}** · Geçersiz {gecersiz} · "
                    f"Skor **%{skor:.1f}** (öldü / (öldü + yaşadı))\n\n")
            f.write("| # | Dosya:satır | Tür | Değişiklik | Sonuç | İlk yakalayan test |\n|---|---|---|---|---|---|\n")
            for m in bitenler:
                f.write(f"| {m.no} | {m.dosya}:{m.satir} | {m.tur} | `{m.aciklama}` | {m.sonuc} | {m.yakalayan} |\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
