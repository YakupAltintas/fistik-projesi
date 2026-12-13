"""Son teslim raporunu (PDF) ve grafiklerini üretir.

Kullanım:  python teslim/rapor_olustur.py
Gerekir:   matplotlib, reportlab (yalnızca bu rapor için; ürün ve testler bunlara bağlı değil)
Çıktı:     teslim/BMH405_Fistik_Son_Teslim_Raporu.pdf, teslim/grafikler/*.png

Sayılar elle girilmiştir ve her birinin kaynağı yanında yazılıdır (docs/16 §7, docs/18 §2,
docs/19 §2.1, hat_kayitlari/). Yeni bir ölçümden sonra buradaki VERİ bölümü güncellenir.
"""
from __future__ import annotations

import os
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,  # noqa: E402
                                SimpleDocTemplate, Spacer, Table, TableStyle)

KOK = os.path.dirname(os.path.abspath(__file__))
GRAFIK = os.path.join(KOK, "grafikler")
CIKTI = os.path.join(KOK, "BMH405_Fistik_Son_Teslim_Raporu.pdf")

# --- Renkler (dataviz referans paleti; doğrulayıcıdan geçti: ilk üç kategorik yuva) ----------
MAVI, TURUNCU, GRI = "#257de0", "#f47230", "#bdbdbd"
METIN, METIN2, IZGARA, YUZEY2 = "#191919", "#666666", "#e6e6e6", "#f5f7fa"

# =========================== VERİ (kaynaklarıyla) ===========================================
# tests/kabul — pytest --collect-only (168 test)
TEST_DOSYA = {
    "test_odeme": 34, "test_durum_makinesi": 34, "test_sozlesme_hatalari": 28,
    "test_teslimat": 15, "test_mutasyon_bosluklari": 14, "test_eszamanlilik": 13,
    "test_avans": 7, "test_uretici": 7, "test_fiyat": 6, "test_hyrum": 4,
    "test_kalite": 3, "test_duzeltme": 2, "test_degismezler (Hypothesis)": 1,
}
# README yol haritası, docs/16 §6–§7
TEST_BUYUME = [("H9\nara teslim", 113), ("H10\neşzamanlılık,\nhata kodları", 140),
               ("H11\nmutasyon\nboşlukları", 154), ("H11\nboş alan\nkuralı", 168)]
# scripts/kapsam.py, 168 test (2026-12-08): satır + dal
KAPSAM = {
    "merkez/hakedis": 100, "merkez/hatalar": 100, "merkez/kullanim": 100, "merkez/stok": 100,
    "merkez/fiyat": 98, "merkez/teslimat": 98, "merkez/uretici": 97, "merkez/avans": 96,
    "kenar/saat": 95, "merkez/odeme": 95, "kenar/sqlite_depo": 94, "merkez/portlar": 94,
    "merkez/kalite": 93, "merkez/para": 90, "kenar/api": 88, "uygulama": 85, "merkez/takvim": 80,
}
KAPSAM_TOPLAM = 94.0
# docs/16 §7.3, §7.5, §7.7 (100 mutant)
MUTASYON_KOSULAR = [("1. İlk ölçüm\n(140 test)", 70, 28, 2), ("2. Boşluk testleri\n(154 test)", 80, 18, 2),
                    ("3. Boş alan kuralı\n(168 test)", 83, 15, 2)]
# docs/16 §7.4 (ilk koşuda yaşayan 28 mutant): (sınıf, sayı, sonuç)
YASAYAN_SINIF = [
    ("A Eşdeğer (dışarıdan fark yok)", 13, "yaşıyor"),
    ("F Gerçek test boşluğu → test eklendi", 8, "öldü"),
    ("D Spesifikasyon belirsiz → kural yazıldı", 3, "öldü"),
    ("E Test kancası sessizce atlanıyordu", 2, "öldü"),
    ("B Ölü kod", 1, "yaşıyor"),
    ("C Sözleşmeden görünmeyen iç durum", 1, "yaşıyor"),
]
# Son durum, dosya bazında (2. koşu + avans/kalite/teslimat için 3. koşu): öldü, yaşadı, geçersiz
MUTASYON_DOSYA = {
    "teslimat": (19, 4, 0), "avans": (17, 4, 0), "uretici": (11, 2, 0), "fiyat": (10, 0, 0),
    "para": (8, 2, 2), "takvim": (6, 1, 0), "kalite": (5, 0, 0), "stok": (3, 0, 0),
    "hakedis": (2, 0, 0), "odeme": (2, 2, 0),
}
# docs/19 §2.1 (prova: geliştirmede yakalanan 19 hata)
HATA_SINIF = [("(3) Test paketimizin eksikliği", 8), ("(2) Spesifikasyon hatası", 7),
              ("(5) Agent davranışı", 3), ("(1) Sorulmamış soru", 1), ("(4) Ürün hatası", 0)]
# hat_kayitlari/2026-12-08_011728.md
HAT = [("1 Derleme", "0,2 sn", "src/ hatasız\nderlendi"), ("2 Birim", "3,2 sn", "51/51"),
       ("3 Kara kutu\nkabul", "75,5 sn", "159 geçti\n9 atlandı"), ("4 Atlama\nkapısı", "0,0 sn", "9 / 9"),
       ("5 Test dosyası\nkapısı", "0,0 sn", "19 özet\naynı"), ("6 Bağımlılık", "1,3 sn", "7 paket\ndoğrulandı")]

# =========================== GRAFİKLER ======================================================
plt.rcParams.update({
    "font.family": "Arial", "font.size": 9, "text.color": METIN, "axes.labelcolor": METIN2,
    "xtick.color": METIN2, "ytick.color": METIN, "axes.edgecolor": IZGARA,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "figure.dpi": 100, "savefig.dpi": 220, "savefig.bbox": "tight",
})


def _eksen(ax, x_etiket=None):
    ax.grid(axis="x", color=IZGARA, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    if x_etiket:
        ax.set_xlabel(x_etiket)


def _kaydet(fig, ad):
    yol = os.path.join(GRAFIK, ad)
    fig.savefig(yol, facecolor="white")
    plt.close(fig)
    return yol


def g_test_dagilimi():
    ogeler = sorted(TEST_DOSYA.items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    ax.barh([a for a, _ in ogeler], [b for _, b in ogeler], color=MAVI, height=0.62)
    for i, (_, b) in enumerate(ogeler):
        ax.text(b + 0.5, i, str(b), va="center", fontsize=8.5, color=METIN)
    _eksen(ax, "test sayısı")
    ax.set_xlim(0, 40)
    return _kaydet(fig, "1_test_dagilimi.png")


def g_test_buyume():
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    x = range(len(TEST_BUYUME))
    ax.bar(x, [b for _, b in TEST_BUYUME], color=MAVI, width=0.5)
    for i, (_, b) in enumerate(TEST_BUYUME):
        ax.text(i, b + 3, str(b), ha="center", fontsize=9, color=METIN)
    ax.set_xticks(list(x), [a for a, _ in TEST_BUYUME], fontsize=8.5)
    ax.grid(axis="y", color=IZGARA, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 190)
    ax.set_ylabel("kara kutu kabul testi")
    ax.tick_params(axis="x", length=0)
    return _kaydet(fig, "2_test_buyumesi.png")


def g_kapsam():
    ogeler = sorted(KAPSAM.items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.barh([a for a, _ in ogeler], [b for _, b in ogeler], color=MAVI, height=0.62)
    for i, (_, b) in enumerate(ogeler):
        ax.text(b + 0.4, i, f"%{b}", va="center", fontsize=8, color=METIN)
    ax.axvline(KAPSAM_TOPLAM, color=METIN2, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(KAPSAM_TOPLAM - 0.4, len(ogeler) - 0.3, f"toplam %{KAPSAM_TOPLAM:.1f}".replace(".", ","),
            ha="right", va="bottom", fontsize=8, color=METIN2)
    _eksen(ax, "satır + dal kapsamı (%)")
    ax.set_xlim(70, 104)
    return _kaydet(fig, "3_kapsam.png")


def g_mutasyon_kosular():
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    etiketler = [k[0] for k in MUTASYON_KOSULAR][::-1]
    veri = MUTASYON_KOSULAR[::-1]
    sol = [0] * len(veri)
    for idx, (ad, renk) in enumerate([("öldü", MAVI), ("yaşadı", TURUNCU), ("geçersiz", GRI)]):
        degerler = [k[1 + idx] for k in veri]
        ax.barh(etiketler, degerler, left=sol, color=renk, height=0.55, label=ad,
                edgecolor="white", linewidth=1.5)
        for i, d in enumerate(degerler):
            if d >= 5:
                ax.text(sol[i] + d / 2, i, str(d), ha="center", va="center", fontsize=8.5,
                        color="white" if renk == MAVI else METIN)
        sol = [s + d for s, d in zip(sol, degerler)]
    for i, k in enumerate(veri):
        skor = 100 * k[1] / (k[1] + k[2])
        ax.text(101.5, i, f"skor %{skor:.1f}".replace(".", ","), va="center", fontsize=9, color=METIN)
    _eksen(ax, "mutant sayısı (100 mutant, merkez modüller)")
    ax.set_xlim(0, 118)
    ax.legend(loc="upper center", bbox_to_anchor=(0.43, 1.22), ncol=3, frameon=False, fontsize=8.5)
    return _kaydet(fig, "4_mutasyon_kosulari.png")


def g_yasayan_siniflar():
    ogeler = YASAYAN_SINIF[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    renk = {"öldü": MAVI, "yaşıyor": TURUNCU}
    ax.barh([a for a, _, _ in ogeler], [b for _, b, _ in ogeler],
            color=[renk[s] for _, _, s in ogeler], height=0.6)
    for i, (_, b, s) in enumerate(ogeler):
        ax.text(b + 0.2, i, f"{b}  ({s})", va="center", fontsize=8.5, color=METIN)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=MAVI, label="şimdi öldürülüyor (13)"),
                       Patch(color=TURUNCU, label="hâlâ yaşıyor, gerekçeli (15)")],
              loc="lower right", frameon=False, fontsize=8.5)
    _eksen(ax, "ilk koşuda yaşayan 28 mutant")
    ax.set_xlim(0, 17)
    return _kaydet(fig, "5_yasayan_mutantlar.png")


def g_mutasyon_dosya():
    ogeler = sorted(MUTASYON_DOSYA.items(), key=lambda x: sum(x[1]))
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ad = [a + ".py" for a, _ in ogeler]
    sol = [0] * len(ogeler)
    for idx, (et, renk) in enumerate([("öldü", MAVI), ("yaşadı", TURUNCU), ("geçersiz", GRI)]):
        d = [v[idx] for _, v in ogeler]
        ax.barh(ad, d, left=sol, color=renk, height=0.6, label=et, edgecolor="white", linewidth=1.5)
        sol = [s + x for s, x in zip(sol, d)]
    for i, (_, v) in enumerate(ogeler):
        ax.text(sum(v) + 0.3, i, f"{v[0]}/{v[0] + v[1]}", va="center", fontsize=8, color=METIN)
    _eksen(ax, "mutant sayısı (son durum)")
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.set_xlim(0, 27)
    return _kaydet(fig, "6_mutasyon_dosya.png")


def g_hata_kaynagi():
    ogeler = HATA_SINIF[::-1]
    toplam = sum(b for _, b in ogeler)
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    ax.barh([a for a, _ in ogeler], [b for _, b in ogeler], color=MAVI, height=0.6)
    for i, (_, b) in enumerate(ogeler):
        ax.text(b + 0.1, i, f"{b}  (%{round(100 * b / toplam)})", va="center", fontsize=8.5, color=METIN)
    _eksen(ax, f"hata sayısı (prova, toplam {toplam})")
    ax.set_xlim(0, 10)
    return _kaydet(fig, "7_hata_kaynagi.png")


def g_hat():
    fig, ax = plt.subplots(figsize=(7.4, 1.9))
    ax.set_xlim(0, 6 * 1.25)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    for i, (ad, sure, sonuc) in enumerate(HAT):
        x = i * 1.25 + 0.05
        ax.add_patch(FancyBboxPatch((x, 0.25), 1.0, 1.1, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor=YUZEY2, edgecolor=MAVI, linewidth=1.2))
        ax.text(x + 0.5, 1.12, ad, ha="center", va="center", fontsize=7.6, weight="bold", color=METIN)
        ax.text(x + 0.5, 0.68, sonuc, ha="center", va="center", fontsize=7.2, color=METIN)
        ax.text(x + 0.5, 0.36, f"GEÇTİ · {sure}", ha="center", va="center", fontsize=6.8, color=METIN2)
        if i < len(HAT) - 1:
            ax.annotate("", xy=(x + 1.2, 0.8), xytext=(x + 1.02, 0.8),
                        arrowprops=dict(arrowstyle="-|>", color=METIN2, lw=1))
    ax.text(3.75, 0.06, "Gece: 7 Mutasyon (yalnızca rapor eder, eşik kapısı değil: Goodhart)",
            ha="center", fontsize=7.4, color=METIN2)
    return _kaydet(fig, "8_dogrulama_hatti.png")


# =========================== PDF ===========================================================
pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-B", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-I", r"C:\Windows\Fonts\ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BI", r"C:\Windows\Fonts\arialbi.ttf"))
from reportlab.lib.fonts import addMapping  # noqa: E402

addMapping("Arial", 0, 0, "Arial")
addMapping("Arial", 1, 0, "Arial-B")
addMapping("Arial", 0, 1, "Arial-I")
addMapping("Arial", 1, 1, "Arial-BI")

ST = {
    "govde": ParagraphStyle("govde", fontName="Arial", fontSize=9.6, leading=13.4, textColor=METIN,
                            spaceAfter=5),
    "kucuk": ParagraphStyle("kucuk", fontName="Arial", fontSize=8.2, leading=10.8, textColor=METIN),
    "kucuk_b": ParagraphStyle("kucuk_b", fontName="Arial-B", fontSize=8.2, leading=10.8, textColor=METIN),
    "not": ParagraphStyle("not", fontName="Arial-I", fontSize=8.4, leading=11.2, textColor=METIN2,
                          spaceAfter=6),
    "h1": ParagraphStyle("h1", fontName="Arial-B", fontSize=16, leading=20, textColor=METIN,
                         spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Arial-B", fontSize=11.5, leading=15, textColor=METIN,
                         spaceBefore=8, spaceAfter=5),
    "sekil": ParagraphStyle("sekil", fontName="Arial-I", fontSize=8.2, leading=10.5, textColor=METIN2,
                            alignment=TA_CENTER, spaceAfter=8),
}


def P(metin, stil="govde"):
    return Paragraph(metin, ST[stil])


def tablo(satirlar, genislikler, baslik=True, stil="kucuk"):
    veri = [[c if not isinstance(c, str) else P(c, "kucuk_b" if (baslik and r == 0) else stil)
             for c in satir] for r, satir in enumerate(satirlar)]
    t = Table(veri, colWidths=[g * cm for g in genislikler], repeatRows=1 if baslik else 0)
    komut = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(IZGARA)),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if baslik:
        komut += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(YUZEY2)),
                  ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor("#c9d3df"))]
    t.setStyle(TableStyle(komut))
    return t


def sekil(yol, aciklama, genislik=16.0):
    from reportlab.lib.utils import ImageReader
    w, h = ImageReader(yol).getSize()
    return KeepTogether([Image(yol, width=genislik * cm, height=genislik * cm * h / w), P(aciklama, "sekil")])


def kutucuklar(ogeler):
    """Büyük sayı + açıklama kutucukları (stat tile)."""
    hucre = []
    for sayi, alt in ogeler:
        hucre.append([Paragraph(f'<font name="Arial-B" size="19" color="{METIN}">{sayi}</font>',
                                ParagraphStyle("k", alignment=TA_CENTER, leading=23)),
                      Paragraph(alt, ParagraphStyle("k2", fontName="Arial", fontSize=7.8, leading=10,
                                                     textColor=METIN2, alignment=TA_CENTER))])
    t = Table([[h for h in hucre]], colWidths=[(16.4 / len(ogeler)) * cm] * len(ogeler))
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(YUZEY2)),
                           ("BOX", (0, 0), (-1, -1), 0, colors.white),
                           ("LINEAFTER", (0, 0), (-2, -1), 3, colors.white),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def sayfa_cercevesi(c, doc):
    c.saveState()
    if doc.page > 1:
        c.setFont("Arial", 7.5)
        c.setFillColor(colors.HexColor(METIN2))
        c.drawString(2 * cm, A4[1] - 1.2 * cm, "BMH405 Yazılım Mühendisliği · Siirt Fıstığı Alım ve Üretici Ödeme Sistemi")
        c.drawRightString(A4[0] - 2 * cm, A4[1] - 1.2 * cm, "Son Teslim Raporu · 8 Aralık 2026")
        c.setStrokeColor(colors.HexColor(IZGARA))
        c.line(2 * cm, A4[1] - 1.35 * cm, A4[0] - 2 * cm, A4[1] - 1.35 * cm)
        c.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Sayfa {doc.page}")
    c.restoreState()


def kapak():
    s = [Spacer(1, 3.2 * cm),
         P('<font size="10" color="#666666">BMH405 YAZILIM MÜHENDİSLİĞİ · DÖNEM PROJESİ</font>'),
         Spacer(1, 0.3 * cm),
         Paragraph("Siirt Fıstığı Alım ve<br/>Üretici Ödeme Sistemi",
                   ParagraphStyle("t", fontName="Arial-B", fontSize=28, leading=34, textColor=METIN)),
         Spacer(1, 0.4 * cm),
         Paragraph("Son Teslim Raporu (Hafta 15)",
                   ParagraphStyle("t2", fontName="Arial", fontSize=15, leading=19, textColor=MAVI)),
         Spacer(1, 1.2 * cm),
         tablo([["Öğrenci", "............................................................"],
                ["Numara", "............................................................"],
                ["Teslim tarihi", "8 Aralık 2026"],
                ["Dil ve çatı", "Python 3.11 + FastAPI (ADR-002) · SQLite (ADR-003)"],
                ["Çalışma biçimi", "Tek kişi (grup arkadaşı yok). Ürün kodunu ayrı bir agent oturumu yazdı; "
                                   "spesifikasyon, test paketi, kararlar ve doğrulama bana ait."]],
               [3.6, 12.6], baslik=False, stil="govde"),
         Spacer(1, 1.0 * cm),
         P("Bu rapor hocanın son teslim listesini (H15-S24) izler: <b>ürün · güncel spesifikasyon · test paketi · "
           "hata kaynağı analizi raporu · karar kayıtları</b>. Her bölümün ayrıntısı depodaki belgededir "
           "(<i>docs/</i> klasörü, numaraları metinde verilmiştir). Bütün sayılar 8 Aralık 2026'da kendi "
           "doğrulama hattımızda ölçülmüştür."),
         Spacer(1, 0.3 * cm),
         P("<b>Henüz elimizde olmayanlar:</b> hocanın arayüz sözleşmesi, müşteri cevapları, değişiklik talebi "
           "belgesi ve açılacak gizli testler. Bunlar gelene kadar taslak sözleşmeyle çalışıldı (ADR-008); "
           "bunlara bağlı her şey raporda açıkça işaretlidir.", "not"),
         PageBreak()]
    return s


def icerik(g):
    s = []
    # 1. Özet ----------------------------------------------------------------------------------
    s += [P("1. Özet", "h1"),
          kutucuklar([("159 / 168", "kara kutu kabul testi geçti<br/>(9'u müşteri kararı bekliyor)"),
                      ("%84,7", "mutasyon skoru<br/>(eşdeğerler hariç %98,8)"),
                      ("%94,0", "kapsam<br/>(satır + dal)"),
                      ("6 / 6", "hat aşaması yeşil<br/>(kapılar dahil)")]),
          Spacer(1, 0.25 * cm),
          kutucuklar([("40", "belirsizlik kaydı"), ("28", "kabul kriteri"), ("11", "değişmez (INV)"),
                      ("8", "karar kaydı (ADR)")]),
          Spacer(1, 0.4 * cm),
          P("Hocanın beş teslim parçası ve durumları:", "h2"),
          tablo([["Parça", "Nerede?", "Durum", "Eksik olan"],
                 ["Ürün", "src/fistik/ — merkez 12 modül, kenar 3 bağdaştırıcı (~1.760 satır), 51 birim testi",
                  "Çalışıyor, hat yeşil", "Hocanın sözleşmesi gelince yalnızca kenar/api.py (ADR-008)"],
                 ["Güncel spesifikasyon", "docs/00–13: varsayımlar, belirsizlikler, senaryolar, kabul kriterleri, "
                  "durum makineleri, sözleşmeler, modüller, mimari, C4 ve arayüz", "Hafta 11'de güncellendi",
                  "Müşteri cevapları (40 belirsizlik açık)"],
                 ["Test paketi", "tests/kabul (168), tests/birim (51), scripts/ (hat, kapsam, mutasyon)",
                  "159 geçti, 9 kasıtlı atlandı", "—"],
                 ["Hata kaynağı analizi raporu", "docs/19", "Şablon + 19 hatalık prova",
                  "Gizli testler açılınca gerçek satırlar"],
                 ["Karar kayıtları", "docs/adr: ADR-001…008", "8 ADR", "ADR-002 kişisel gerekçe; talep gelince ADR-009"]],
                [3.2, 6.4, 3.0, 4.0]),
          Spacer(1, 0.3 * cm),
          P("<b>Ana sonuç.</b> Kendi geliştirmemizde bulunan 19 hatanın %79'u spesifikasyondan ya da "
            "doğrulamadan geldi, hiçbiri üründen gelmedi (§8). Agent'ın yazdığı kod, spesifikasyonu ve testleri "
            "izledi; zayıf halka ne istediğimizi yazmak ve bunu sınamaktı. Mutasyon analizi kapsamın tek başına "
            "yetmediğini somut olarak gösterdi: %92,5 kapsamda 28 mutant yaşıyordu."),
          PageBreak()]

    # 2. Süreç ---------------------------------------------------------------------------------
    s += [P("2. Süreç: hocanın haftalık sırası", "h1"),
          P("Her adım hocanın haftalık isteğine karşılık gelir. Testler koddan <b>önce</b> spesifikasyondan "
            "yazıldı; kodu ayrı bir agent oturumu yazdı; test dosyaları SHA-256 özetleriyle korundu."),
          tablo([["Hafta", "Çıktı", "Belge"],
                 ["H3–H4", "Belirsizlik kaydı (40), önceliklendirilmiş müşteri soruları, paydaş soğanı", "01, 02, 03"],
                 ["H5", "Çalışma varsayımları (V-01…19), kapsam diyagramı, kullanım senaryoları (8), "
                        "kabul kriterleri (28), kalite senaryoları (8)", "00, 04–07"],
                 ["H6", "Durum makineleri (teslimat, avans) ve geçiş tabloları; değişmezler (11), "
                        "işlem sözleşmeleri (S-01…07)", "08, 09"],
                 ["H7", "Modüller (her biri gizlediği kararla), derin arayüzler, iki ayrıştırmanın karşılaştırması", "10"],
                 ["H8", "Mimari stil (içi hexagonal modüler monolit), kalite nitelikleri, ödünleşimler", "11"],
                 ["H9", "ADR-001…007, C4 çizimleri, arayüz sözleşmesi taslağı, Hyrum notları; "
                        "kara kutu doğrulama paketi (ara teslim: 113 test)", "12, 13, 14, adr/"],
                 ["H10", "Bağlam paketi ve görevler; ürün (ayrı agent); bağımsız doğrulama; ADR-008", "15, 16"],
                 ["H11", "Kapsam ve mutasyon ölçümü, 28 yaşayan mutantın sınıflandırılması, 29 yeni test, "
                         "boş alan kuralı; değişiklik talebi şablonu ve provası", "16 §7, 17"],
                 ["H12", "Doğrulama hattı (6 aşama + gece mutasyonu), test dosyası, atlama ve bağımlılık kapıları", "18"],
                 ["H13–H14", "Hata kaynağı analizi şablonu ve provası; sözlü savunma hazırlığı", "19, 20"],
                 ["H15", "Son teslim kontrol listesi, güvenlik ve KVKK; bu rapor", "21"]],
                [2.2, 11.6, 2.8]),
          Spacer(1, 0.4 * cm),
          sekil(g["buyume"], "Şekil 1. Kara kutu kabul testlerinin sayısı. Her artışın nedeni bir doğrulama "
                              "bulgusu: H10'da eşzamanlılık ve hata kodları, H11'de mutasyonun gösterdiği boşluklar."),
          PageBreak()]

    # 3. Ürün ---------------------------------------------------------------------------------
    s += [P("3. Ürün", "h1"),
          P("<b>Mimari (ADR-001):</b> içi hexagonal modüler monolit. Merkezde iş kuralları vardır ve merkez "
            "FastAPI, SQLite ya da saat bilmez (agent'ın mimari testi bunu denetler). Kenarda üç bağdaştırıcı "
            "bulunur: HTTP arayüzü (kenar/api.py), SQLite deposu ve ayarlanabilir saat. Hocanın sözleşmesi "
            "gelince yalnızca HTTP bağdaştırıcısı ve test sürücüsü değişecek (ADR-008)."),
          tablo([["Merkez modülü", "Gizlediği karar", "Sözleşme"],
                 ["uretici", "Hangi bilgiler zorunlu, kimlik (TC) nasıl doğrulanır", "S-01"],
                 ["teslimat", "Teslimat yaşam döngüsü: hangi durumda hangi işleme izin var (DM-1)", "S-02, S-07"],
                 ["fiyat", "Fiyat nasıl saklanır, bir an için hangi fiyat geçerli (ADR-005)", "S-03"],
                 ["kalite", "Hangi kalite sınıfları var, RET nasıl ele alınır", "S-04"],
                 ["hakedis", "Değerden hak edişe: %2 kesinti, yuvarlama hangi kalemde", "S-06"],
                 ["avans", "Avans sınırı (50.000 TL), mahsup sırası (DM-2)", "S-05"],
                 ["odeme", "Ödemenin bölünmezliği, çift ödemenin engellenmesi (ADR-004)", "S-06"],
                 ["stok", "Stokun kırılımı (sınıf bazında kg), güncellenme yolu (ADR-007)", "INV-07"],
                 ["para, takvim", "Para ve ağırlık hassasiyeti, yarım yukarı yuvarlama (ADR-006); "
                                  "Türkiye saatiyle gün (V-04)", "M-11, M-12"],
                 ["kullanim, portlar, hatalar", "Kullanım senaryolarını iş birimi içinde yürütmek; "
                                                "dış dünyaya açılan portlar; hata kodları", "—"]],
                [3.4, 10.2, 3.0]),
          Spacer(1, 0.3 * cm),
          P("İnsan onay noktalarında (para, bölünmezlik) incelenenler", "h2"),
          tablo([["Onay noktası", "Bulgu"],
                 ["Para hesabında float", "Hiçbir yerde yok. JSON bile Decimal olarak okunuyor; SQLite'ta tutarlar metin"],
                 ["Yuvarlama", "Kuruşa ROUND_HALF_UP; değer ve kesinti ayrı ayrı (ADR-006)"],
                 ["Kesinti ve avans sırası", "Kesinti değer üzerinden, avanstan önce (V-12); düşülen = min(açık avans, hak ediş)"],
                 ["Bölünmezlik", "Tek iş birimi, BEGIN IMMEDIATE, hata olursa ROLLBACK; odeme.teslimat_id UNIQUE"],
                 ["Test girdilerine özel koşul", "Test değerleri (12.5, 4900, 300.45 …) kodun hiçbir koşulunda yok"],
                 ["Test dosyalarına dokunma", "Agent oturumundan önce ve sonra SHA-256 özetleri aynı"]],
                [4.4, 12.2]),
          PageBreak()]

    # 4. Spesifikasyon ---------------------------------------------------------------------------
    s += [P("4. Güncel spesifikasyon", "h1"),
          tablo([["Parça", "Sayı", "Not"],
                 ["Belirsizlik kaydı (B-xx)", "40", "Her biri için olası yorumlar, LLM'in sessiz varsayımı ve müşteriye soru. "
                                                     "Müşteri cevapları gelmediği için hepsi açık"],
                 ["Çalışma varsayımları (V-xx)", "19", "Cevap gelene kadar geçerli kararlar; her biri bir belirsizliğe bağlı"],
                 ["Kullanım senaryoları (UC)", "8", "Ana ve alternatif akışlar"],
                 ["Kabul kriterleri (AC)", "28", "Verilen-Olduğunda-O zaman; 6'sı sınır ya da durum tablosu içeriyor"],
                 ["Kalite senaryoları (KS)", "8", "Ölçülebilir yanıt ölçüleriyle"],
                 ["Durum makineleri", "2", "Teslimat (DM-1, 28 hücre) ve avans (DM-2); 7 \"?\" hücresi müşteri kararı bekliyor"],
                 ["Değişmezler / işlem sözleşmeleri", "11 / 7", "INV-01…11; S-01…07 (ön koşul, son koşul, dokunulmayanlar)"],
                 ["Modüller", "12", "Her biri gizlediği kararla (Parnas)"],
                 ["Arayüz sözleşmesi (taslak)", "13 uç nokta", "Ayrıca 2 test kancası. Para 2, ağırlık 1 basamaklı metin; hata önceliği 404 → 422 → 409"]],
                [4.6, 2.2, 9.8]),
          Spacer(1, 0.3 * cm),
          P("Hafta 11'de spesifikasyona yapılan değişiklikler", "h2"),
          P("<b>Boş alan kuralı</b> (onaylandı, 8 Aralık 2026): boş, null ya da gönderilmemiş zorunlu alan → "
            "422 ZORUNLU_ALAN_EKSIK; dolu ama geçersiz değer → alana özgü kod. Mutasyon analizi, kodun bu ayrımı "
            "yaptığını ama spesifikasyonun söylemediğini gösterdi. Testi koda bakarak sıkılaştırmak yerine önce "
            "kural yazıldı, sonra 15 test eklendi. Bu testler kodu gördükten sonra yazıldığı için <i>regresyon</i> "
            "testidir, bağımsız kâhin değildir; bu durum belgede açıkça yazılı."),
          P("<b>Avans uç noktasına 404:</b> kayıtsız üreticiye avans URETICI_BULUNAMADI ile reddedilir. Yeni bir "
            "karar değil, genel \"404 kayıt yok\" kuralının bu satırda açıkça yazılması."),
          P("<b>Sözleşme dışı kalan bir bulgu:</b> avansın iç durumu (açık / kısmen mahsup / kapandı) API'den "
            "okunamıyor. Kara kutu testleri bunu ilke olarak göremez; hocanın sözleşmesine bakılacak."),
          PageBreak()]

    # 5. Test paketi -------------------------------------------------------------------------------
    s += [P("5. Test paketi", "h1"),
          P("168 kara kutu testi ürünü yalnızca HTTP üzerinden sınar. Her koşu kendi portunda, kendi geçici "
            "veritabanıyla açılan yeni bir sunucuya karşı yapılır. Testlerin dili iş dilidir; sözleşmenin biçimi "
            "yalnızca sürücü katmanındadır (surucu.py), böylece gerçek sözleşme gelince testler değişmez."),
          sekil(g["dagilim"], "Şekil 2. Test dosyalarına göre kabul testleri (toplam 168). Ödeme karar tablosu ve "
                               "durum makinesinin her hücresi en büyük iki grup."),
          tablo([["Teknik", "Nerede kullanıldı?"],
                 ["Denklik sınıfları ve sınır değerleri", "TC biçimi, fiyat sınırları, avans sınırı (50.000,00 / 50.000,01), "
                                                         "kuruş yuvarlaması (AC-22, AC-22b)"],
                 ["Karar tablosu", "Ödeme: değer 5.000, kesinti 100, hak ediş 4.900; avans 0 / 1.000 / 4.899,99 / 4.900 / 4.900,01 / 10.000"],
                 ["Durum geçiş testleri", "DM-1'in her hücresi; \"—\" hücreleri için olumsuz testler"],
                 ["Özellik tabanlı (Hypothesis)", "Rastgele işlem dizileri; her adımdan sonra değişmezler (INV-01…11)"],
                 ["Eşzamanlılık", "Aynı TC'ye eşzamanlı kayıt, eşzamanlı avans, ödeme ile avans aynı anda; tekrarlı"],
                 ["Hyrum testleri", "Dışarıdan gözlenen sıra ve biçim (liste sırası, sabit basamaklı metin)"]],
                [5.0, 11.6]),
          Spacer(1, 0.3 * cm),
          sekil(g["kapsam"], "Şekil 3. Kabul paketinin dosya bazında kapsamı (satır + dal). takvim.py'deki %80'in "
                              "nedeni ölü kod (ayni_gun hiç çağrılmıyor)."),
          P("<b>Kapsam neden tek başına ölçü değil?</b> Kapsam yalnızca hangi satırın çalıştığını söyler, sonucun "
            "denetlenip denetlenmediğini söylemez. Bu yüzden kapsam bir eşik olarak kullanılmadı (Goodhart); "
            "testlerin gücü mutasyonla ölçüldü (§6).", "not"),
          PageBreak()]

    # 6. Mutasyon -----------------------------------------------------------------------------------
    s += [P("6. Testler yanlış bir sistemi fark edebiliyor mu? (mutasyon)", "h1"),
          P("Hoca notun %20'sini ürüne bilerek hata koyup test paketimizin bunları yakalamasına veriyor. Bunun "
            "provası için merkez modüllerde 100 mutant üretildi (karşılaştırma, aritmetik, değil, ad, sabit "
            "değiştirme ve raise → pass). mutmut Windows'ta çalışmadığı için (fork kullanıyor, testleri aynı "
            "süreçte koşuyor) her mutantı kendi sunucusunda kara kutu olarak deneyen küçük bir betik yazıldı."),
          sekil(g["kosular"], "Şekil 4. Üç mutasyon koşusu. Skor = öldü / (öldü + yaşadı); geçersiz 2 mutant "
                               "betiğin bilinen sınırından (import satırı da değişiyor)."),
          sekil(g["yasayan"], "Şekil 5. İlk koşuda yaşayan 28 mutantın tek tek sınıflandırılması. 13'ü yeni test, "
                               "kural ya da altyapı düzeltmesiyle öldü; 15'i gerekçesiyle yaşıyor."),
          P("<b>Eşdeğer mutantlar neden öldürülmedi?</b> Örneğin veritabanının sonradan değiştirdiği yer tutucu "
            "numara (0 → 1) ya da birbirini örten iki savunma (uygulamadaki denetim ve UNIQUE kısıtı). Bunları "
            "öldürmek için koda bakarak test yazmak gerekirdi; bu, testi spesifikasyondan değil "
            "gerçekleştirmeden türetmek olurdu. Hedef %100 değil, yaşayan her mutantın gerekçesini bilmekti."),
          sekil(g["dosya"], "Şekil 6. Dosya bazında son durum (öldü / toplam). Yaşayanların hepsi Şekil 5'teki "
                             "A, B, C sınıflarında."),
          P("En çok şey öğreten boşluk: \"hep tek avans\"", "h2"),
          P("Ödeme karar tablosu sınırları dikkatle sınıyordu ve o satırın kapsamı %100'dü. Ama her satırda "
            "<b>tek</b> avans vardı. Mahsup döngüsünde kalan hak edişi azaltmak yerine <b>artıran</b> mutant "
            "yaşadı: iki açık avansla üreticiye eksi para ödenecekti. \"Kaç avans?\" (0, 1, çok) bir denklik "
            "sınıfı olarak hiç düşünülmemişti. Şimdi 3.000 + 3.000 TL avans ve 4.900 TL hak ediş testi "
            "(düşülen 4.900, ödenecek 0, kalan avans 1.100) bu mutantı öldürüyor."),
          PageBreak()]

    # 7. CI ---------------------------------------------------------------------------------------------
    s += [P("7. Doğrulama hattı (Hafta 12)", "h1"),
          P("Hocanın üç isteği: test paketi her değişiklikte kendiliğinden çalışsın; agent bir test dosyasını "
            "değiştirdiyse insan onaylamadan birleştirilmesin; değişiklik talebinde eski testlerin hâlâ geçtiği "
            "her seferinde denetlensin. Aşamalar scripts/hat.py içinde; GitHub Actions aynı betiği çağırır, "
            "böylece yerel koşu ile CI arasında fark olmaz."),
          sekil(g["hat"], "Şekil 7. Doğrulama hattının son koşusu (hat_kayitlari/2026-12-08_011728.md). "
                           "Toplam süre yaklaşık 80 saniye."),
          P("Kapıların kırmızıya dönebildiğinin kanıtı", "h2"),
          tablo([["Deneme", "Beklenen", "Gözlenen"],
                 ["Değişiklik yok, tam hat", "Yeşil", "YEŞİL: 6/6 aşama"],
                 ["test_odeme.py'ye satır eklendi (agent'ın beklenen değeri değiştirmesi gibi), onaysız",
                  "Kırmızı", "KALDI: \"Test dosyası değişti … İnsan onayı gerekli\""],
                 ["Aynı değişiklik, insan onayıyla (--onay)", "Yeşil, onay kayda geçer", "GEÇTİ"],
                 ["requirements-test.txt'ye uydurma paket \"fastapii\"", "Kırmızı",
                  "KALDI: \"doğrulanmamış paket: fastapii\""],
                 ["Saat kancası bozuk (mutant)", "Kırmızı (eskiden testler sessizce atlanıyordu)", "ÖLDÜ"]],
                [7.4, 3.8, 5.4]),
          Spacer(1, 0.3 * cm),
          tablo([["Kapı", "Neden var?"],
                 ["Atlama kapısı (atlanan ≤ 9)", "Testi skip yapmak bir test kandırma belirtisidir (H11). "
                                                 "Kanca bozulursa test atlanmaz, kalır"],
                 ["Test dosyası kapısı (SHA-256)", "H12 kapısı. GitHub'da ikinci katman: PR etiketi "
                                                   "\"test-degisikligi-onaylandi\" + CODEOWNERS + dal koruması"],
                 ["Bağımlılık kapısı", "LLM'ler var olmayan paket adları uydurabilir (slopsquatting, H15)"],
                 ["Mutasyon (gece, eşik yok)", "Eşik hedefe dönüşürse kandırılır; skor yalnızca raporlanır"]],
                [5.0, 11.6]),
          PageBreak()]

    # 8. Hata kaynağı -------------------------------------------------------------------------------------
    s += [P("8. Hata kaynağı analizi", "h1"),
          P("Gizli testler henüz açılmadı. Rapor hocanın şablonuyla (H14-S23) hazır ve geliştirme sırasında "
            "<b>kendi</b> yakaladığımız 19 hatayla prova edildi. Kişi adı kök neden olarak yazılmadı; "
            "\"agent yaptı\" tek başına sınıf sayılmadı, neden yakalanmadığı da yazıldı."),
          sekil(g["hata"], "Şekil 8. Prova: 19 hatanın kaynağa göre dağılımı (docs/19 §2.1)."),
          tablo([["Örnek", "Sınıf", "Neden o anda yakalanmadı?", "Ders"],
                 ["İki belge farklı hata kodu söylüyordu (S-07 ile sözleşme)", "(2) Spesifikasyon",
                  "Belgeler ayrı haftalarda yazıldı, çapraz okunmadı", "Hata kodlarının tek listesi"],
                 ["Düzeltmeyi kimin yaptığı bilinmiyor; rol sözleşmede yok", "(1) Sorulmamış soru",
                  "Oturum açma kapsam dışı sayıldı, ama AC-26 buna dayanıyor", "Her AC'nin öznesi için "
                  "\"sistem bu kişiyi nereden biliyor?\""],
                 ["Agent sözleşmede olmayan bir alan ekledi", "(5) Agent davranışı",
                  "Yakalandı: insan onay noktasında", "\"Boşluğu bildir, alan ekleme\" kuralı"],
                 ["Paylaşılan sunucuda iki koşu birbirinin verisini sildi", "(3) Test paketi",
                  "Testler tek koşu için tasarlanmıştı", "Her koşuya kendi sunucusu"],
                 ["Hep tek avans; gün sınırı hiç denenmedi", "(3) Test paketi",
                  "Kapsam %100'dü, sonuç denetlenmiyordu", "0 / 1 / çok; gece yarısı ve UTC"],
                 ["Ölü kod, kullanılmayan dönüş değeri", "(5) Agent davranışı",
                  "İnceleme para kurallarına odaklandı", "Kapsamı %90'ın altındaki dosyalara bakmak"]],
                [4.6, 2.6, 4.8, 4.6]),
          Spacer(1, 0.3 * cm),
          P("<b>Gizli testler açılınca:</b> koda o girdiye özel durum yazılmaz (Goodhart: kalan gizli testlerde "
            "kaybettirir). Önce spesifikasyona dönülür; genel kural düzeltilir; önce spesifikasyon ve test, sonra "
            "ürün; hat yeşile dönmeden bitmiş sayılmaz. En çok (1) sorulmamış soru sınıfını bekliyoruz, çünkü "
            "müşteri cevapları elimizde değil."),
          PageBreak()]

    # 9. ADR -------------------------------------------------------------------------------------------
    s += [P("9. Karar kayıtları", "h1"),
          P("Biçim: Nygard (bağlam, seçenekler, karar, her reddedilen seçenek için gerekçe, olumlu ve olumsuz "
            "sonuçlar). Kabul edilmiş bir ADR silinmez; karar değişirse yeni ADR yazılır."),
          tablo([["No", "Karar", "Durum", "En önemli gerekçe"],
                 ["001", "İçi hexagonal modüler monolit", "Kabul", "Tek kooperatif, tek kantar; dağıtık işlem ödemenin "
                                                                  "bölünmezliğini zorlaştırırdı"],
                 ["002", "Python + FastAPI", "Kabul", "Decimal standart kütüphanede; otomatik sözleşme belgesi. "
                                                      "Kişisel gerekçe öğrenci tarafından eklenecek"],
                 ["003", "SQLite, depo portu arkasında", "Kabul", "Ayrı veritabanı sunucusu gerektirmez; depo portu sayesinde değiştirilebilir"],
                 ["004", "Ödemenin bölünmezliği, çift ödeme", "Kabul", "Tek iş birimi + yazma kilidi + UNIQUE + istek kimliği"],
                 ["005", "Fiyatın geçerli olduğu an", "Önerildi", "Tartım anı varsayıldı; müşteri cevabı bekliyor (B-02)"],
                 ["006", "Para ve yuvarlama", "Kabul", "Decimal, kuruşa yarım yukarı, metin olarak taşıma; float yok"],
                 ["007", "Stokun güncellenme yolu", "Kabul", "Stoku yalnızca teslimat modülü, aynı işlemin içinde değiştirir; olay kuyruğu reddedildi (INV-07)"],
                 ["008", "Taslak sözleşmeyle geliştirme", "Kabul", "Gerçek sözleşme gelince yalnızca api.py ve surucu.py değişir"]],
                [1.2, 4.6, 2.0, 8.8]),
          Spacer(1, 0.5 * cm),
          P("10. Değişiklik talebi ve sözlü savunma hazırlığı", "h1"),
          P("Hocanın değişiklik talebi gelince beş adım izlenecek: etki analizi → ADR → önce spesifikasyon ve "
            "testler (hat <b>kırmızı</b> olmalı) → sonra ürün → regresyon (eski 159 test). Şablon ve kontrol "
            "listesi docs/17'de, regresyon taban çizgisi ölçülmüş durumda."),
          tablo([["Prova", "Etkilenen modül", "En büyük etki", "Kritik soru"],
                 ["\"Kalite sınıfına göre farklı avans oranı\" (hocanın örnek talebi)", "2 (avans + teslimata sorgu); "
                  "Hafta 7 tahminiyle aynı", "Testlerin kurulumu: avans teslimatsız veriliyordu",
                  "\"Oran\" neyin yüzdesi? Ödeme yapıldıkça teminat azalırsa?"],
                 ["\"Aynı üretici aynı gün en fazla iki teslimat\" (canlı değişiklik örneği)", "1 (teslimat); gün "
                  "hesabı zaten takvim modülünde", "Aynı üreticiye döngüyle teslimat yapan 4 test",
                  "Reddedilen teslimat sayılır mı? 23:59:59 / 00:00:00"],
                 ["\"Avans, teslimat değerinin %40'ını geçemez\"", "2", "Avans kurulumu", "Tam %40 kabul, %40 + 1 kuruş red"]],
                [4.6, 3.6, 4.2, 4.2]),
          Spacer(1, 0.3 * cm),
          P("<b>Üç dakikalık sunum:</b> (1) ödemenin bölünmezliği (ADR-004) — kilidi kaldıran mutant eşzamanlılık "
            "testinde 5 tekrardan birinde öldü; (2) para Decimal ve metin (ADR-006) — float mutantını yakalamak "
            "için AC-22b eklendi; en çok öğreten hata: \"hep tek avans\" (§6). Ayrıntı: docs/20."),
          PageBreak()]

    # 11. Güvenlik --------------------------------------------------------------------------------------
    s += [P("11. Güvenlik, KVKK ve sorumluluk", "h1"),
          tablo([["Konu", "Durum"],
                 ["Bağımlılıklar (slopsquatting)", "Ürün: fastapi, uvicorn, pydantic. Test: pytest, hypothesis, httpx, coverage. "
                                                   "7 paket sürümüyle doğrulanmış listede; listede olmayan paket hattı kırmızı yapıyor"],
                 ["En az yetki", "Agent'a yalnızca spesifikasyon, sözleşme ve testler verildi; gerçek veri, şifre, .env yok. "
                                 "Test verisi sentetik (TC'ler 10000000001'den sayılarak üretiliyor)"],
                 ["Kişisel veri", "Veritabanı dosyası sürüm kontrolü dışında. Hiçbir cevapta TC dönmüyor (Hyrum tablosu)"],
                 ["KVKK bulgusu", "Taslak sözleşmede GET /ureticiler?tc=… TC'yi URL'ye koyuyor ve erişim kaydına düşüyor. "
                                  "Öneri: --no-access-log; sorguyu POST gövdesine taşımak (sözleşme kararı); kayıtta maskeleme"],
                 ["Para kararları", "Yalnızca belirlenimci modüller (hakedis, avans, odeme), hepsi Decimal. Sistemde LLM özelliği yok"],
                 ["Mesleki sorumluluk", "Doğrulanmamış kod bitti sayılmadı; bilinen sınırlar belgelerde açıkça yazılı "
                                        "(kanıtlanamayan bulgu, regresyon sayılan testler)"]],
                [4.2, 12.4]),
          Spacer(1, 0.5 * cm),
          P("12. Açık işler ve bilinen sınırlar", "h1"),
          tablo([["İş", "Kimde?", "Ne zaman?"],
                 ["ADR-002'ye kişisel gerekçe", "Öğrenci", "Teslimden önce"],
                 ["Hocaya yazılı sorular: arayüz sözleşmesi, tek kişilik çalışma, test kancaları, düzeltmeyi yapanın kimliği", "Öğrenci", "Hemen"],
                 ["Müşteri cevapları gelince 9 atlanan testi açmak, ADR-005'i karara bağlamak", "Öğrenci + hat", "Cevap gelince"],
                 ["Depoyu GitHub'a yüklemek; CODEOWNERS'a kullanıcı adı; dal koruması; onay etiketi", "Öğrenci", "Teslimden önce"],
                 ["Değişiklik talebi (docs/17 §3) ve ADR-009", "Öğrenci + agent", "Belge gelince"],
                 ["Gizli testler açılınca docs/19 §1.1", "Öğrenci", "H13"],
                 ["Agent'a öneriler: ölü kod (ayni_gun), kullanılmayan dönüş değeri", "Agent oturumu", "Sonraki tur"]],
                [10.6, 3.0, 3.0]),
          Spacer(1, 0.3 * cm),
          P("Bu rapor <i>teslim/rapor_olustur.py</i> ile üretildi; grafikler <i>teslim/grafikler/</i> altında. "
            "Bütün hat yeniden koşmak için: <i>python scripts/hat.py</i>.", "not")]
    return s


def main():
    os.makedirs(GRAFIK, exist_ok=True)
    g = {"dagilim": g_test_dagilimi(), "buyume": g_test_buyume(), "kapsam": g_kapsam(),
         "kosular": g_mutasyon_kosular(), "yasayan": g_yasayan_siniflar(), "dosya": g_mutasyon_dosya(),
         "hata": g_hata_kaynagi(), "hat": g_hat()}
    doc = SimpleDocTemplate(CIKTI, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.9 * cm, bottomMargin=1.8 * cm,
                            title="Siirt Fıstığı Alım ve Üretici Ödeme Sistemi — Son Teslim Raporu",
                            author="BMH405 Dönem Projesi", subject="Son teslim (Hafta 15)")
    doc.build(kapak() + icerik(g), onFirstPage=sayfa_cercevesi, onLaterPages=sayfa_cercevesi)
    print("PDF:", CIKTI)


if __name__ == "__main__":
    main()
