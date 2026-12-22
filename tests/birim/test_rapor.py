"""M-09 Raporlama ve teslimatta izinli işlemler (beyaz kutu).

Beklenen değerler koddan önce, spesifikasyondan yazıldı:
  * docs/05 UC-08: günlük alım (teslimat sayısı, kg, tutar), sınıf bazında toplamlar,
    üretici hesap dökümü (teslimatlar, avanslar, ödemeler, kalan borç).
  * docs/10 §3 ve UC-08 kuralı (H7-S10/S12): Raporlama tabloları kendisi okumaz,
    ilgili modüllere SORAR ve kuralları YENİDEN UYGULAMAZ.
  * docs/08 DM-1 geçiş tablosu: hangi durumda hangi olaya izin var.
  * docs/09 S-06: kesinti = değer × %2, hak ediş = değer − kesinti,
    düşülen = min(açık avans, hak ediş), ödenecek = hak ediş − düşülen.
VARSAYIM (B-33 açık): "alınan ürün" = tartılan net, reddedilenler hariç.
"""
import ast
import pathlib
from datetime import date
from decimal import Decimal

import fistik
from conftest import ORNEK, an
from fistik.merkez import avans, hakedis
from fistik.merkez.kalite import KaliteSinifi as K

TC1, TC2 = "11111111111", "22222222222"
G15, G16 = date(2026, 9, 15), date(2026, 9, 16)


def _senaryo(sistem, saat):
    """15 Eylül: fiyat var. 16 Eylül: fiyat yok."""
    u1 = sistem.uretici_kaydet(TC1, "Ahmet Aslan", "0532")
    u2 = sistem.uretici_kaydet(TC2, "Fatma Çelik", "0533")
    sistem.fiyat_gir("2026-09-15", ORNEK)                       # 400 / 350 / 300
    saat.ayarla(an("08:30:00"))
    sistem.avans_ver(u1.no, "1000.00", "a-1")
    saat.ayarla(an("08:40:00"))
    sistem.avans_ver(u2.no, "500.00", "a-2")
    saat.ayarla(an("09:00:00"))
    t1 = sistem.teslimat_tart(TC1, "101.0", "1.0")              # net 100,0
    sistem.sinif_ver(t1.no, "BIRINCI")                          # değer 40.000,00
    saat.ayarla(an("10:00:00"))
    sistem.odeme_yap(t1.no, "o-1")                              # 800 / 39.200 / 1.000 / 38.200
    t2 = sistem.teslimat_tart(TC2, "50.0", "0.0")
    sistem.sinif_ver(t2.no, "IKINCI")                           # değer 17.500,00, ödenmedi
    t3 = sistem.teslimat_tart(TC2, "20.0", "0.0")
    sistem.sinif_ver(t3.no, "RET")
    saat.ayarla(an("23:59:59"))
    t4 = sistem.teslimat_tart(TC1, "10.0", "0.0")               # sınıf bekliyor (15 Eylül'ün son saniyesi)
    saat.ayarla(an("00:00:00", "2026-09-16"))
    t5 = sistem.teslimat_tart(TC2, "30.0", "0.0")               # 16 Eylül: fiyat yok
    sistem.sinif_ver(t5.no, "UCUNCU")                           # değer hesaplanamaz
    return u1, u2, t1, t2, t3, t4, t5


def test_donem_raporu_tek_gun(sistem, saat):
    _senaryo(sistem, saat)
    r = sistem.donem_raporu("2026-09-15", "2026-09-15")
    assert r.teslimat_sayisi == 4
    assert r.alinan_kg == Decimal("160.0")                      # 100 + 50 + 10; ret hariç
    assert (r.reddedilen.adet, r.reddedilen.kg) == (1, Decimal("20.0"))
    assert (r.sinif_bekleyen.adet, r.sinif_bekleyen.kg) == (1, Decimal("10.0"))
    assert (r.siniflar[K.BIRINCI].adet, r.siniflar[K.BIRINCI].kg, r.siniflar[K.BIRINCI].deger) == (
        1, Decimal("100.0"), Decimal("40000.00"))
    assert (r.siniflar[K.IKINCI].adet, r.siniflar[K.IKINCI].kg, r.siniflar[K.IKINCI].deger) == (
        1, Decimal("50.0"), Decimal("17500.00"))
    assert (r.siniflar[K.UCUNCU].adet, r.siniflar[K.UCUNCU].kg) == (0, Decimal("0"))
    o = r.odeme
    assert (o.adet, o.deger, o.kesinti, o.hak_edis, o.dusulen_avans, o.odenecek) == (
        1, Decimal("40000.00"), Decimal("800.00"), Decimal("39200.00"), Decimal("1000.00"), Decimal("38200.00"))
    assert (r.avans_adet, r.avans_tutar) == (2, Decimal("1500.00"))
    assert [(g.gun, g.teslimat_sayisi, g.alinan_kg, g.odenen) for g in r.gunluk] == [
        (G15, 4, Decimal("160.0"), Decimal("38200.00"))]


def test_donem_raporu_gun_siniri_takvim_modulunden(sistem, saat):
    """23:59:59 tartımı 15 Eylül'e, 00:00:00 tartımı 16 Eylül'e düşer (M-11)."""
    _senaryo(sistem, saat)
    r = sistem.donem_raporu("2026-09-15", "2026-09-16")
    assert r.teslimat_sayisi == 5
    assert [(g.gun, g.teslimat_sayisi, g.alinan_kg, g.odenen) for g in r.gunluk] == [
        (G15, 4, Decimal("160.0"), Decimal("38200.00")),
        (G16, 1, Decimal("30.0"), Decimal("0"))]


def test_donem_raporu_tarihleri_dogrular_ve_siralar(sistem, saat):
    _senaryo(sistem, saat)
    r = sistem.donem_raporu("2026-09-16", "2026-09-15")         # ters verilirse yer değiştirir
    assert (r.bas, r.bit) == (G15, G16)


def test_uretici_dokumu_acik_avansi_avans_modulune_sorar(sistem, saat):
    u1, u2, t1, t2, t3, t4, t5 = _senaryo(sistem, saat)
    d1 = sistem.uretici_dokumu(u1.no)
    assert [t.no for t in d1.teslimatlar] == [t1.no, t4.no]     # tartım zamanına göre artan (docs/12 §5)
    assert len(d1.avanslar) == 1 and len(d1.odemeler) == 1
    assert d1.acik_avans == Decimal("0.00")
    assert d1.alinan_kg == Decimal("110.0")
    assert d1.odenen == Decimal("38200.00")
    d2 = sistem.uretici_dokumu(u2.no)
    assert [t.no for t in d2.teslimatlar] == [t2.no, t3.no, t5.no]
    assert d2.acik_avans == sistem.uretici_sorgula(TC2)[1] == Decimal("500.00")
    assert d2.alinan_kg == Decimal("80.0")
    assert d2.odenen == Decimal("0")


def test_uretici_ozetleri(sistem, saat):
    u1, u2, *_ = _senaryo(sistem, saat)
    oz = {o.uretici.no: o for o in sistem.uretici_ozetleri()}
    assert (oz[u1.no].teslimat_sayisi, oz[u1.no].alinan_kg, oz[u1.no].acik_avans, oz[u1.no].odenen) == (
        2, Decimal("110.0"), Decimal("0.00"), Decimal("38200.00"))
    assert (oz[u2.no].teslimat_sayisi, oz[u2.no].alinan_kg, oz[u2.no].acik_avans, oz[u2.no].odenen) == (
        3, Decimal("80.0"), Decimal("500.00"), Decimal("0"))


def test_gun_ozeti_bekleyenleri_teslimat_modulune_sorar(sistem, saat):
    _senaryo(sistem, saat)
    g = sistem.gun_ozeti("2026-09-16")
    assert (g.teslimat_sayisi, g.alinan_kg, g.odeme_sayisi, g.odenen) == (1, Decimal("30.0"), 0, Decimal("0"))
    assert g.sinif_bekleyen == 1                                # t4
    assert g.fiyat_bekleyen == 1                                # t5: sınıflı ama fiyatsız
    assert (g.odeme_bekleyen, g.odeme_bekleyen_deger) == (1, Decimal("17500.00"))  # t2; t5'in değeri yok
    assert g.acik_avans_toplami == Decimal("500.00")
    assert g.uretici_sayisi == 2


def test_izinli_islemler_dm1_gecis_tablosuyla_ayni(sistem, saat):
    _, _, t1, t2, t3, t4, t5 = _senaryo(sistem, saat)
    izinli = lambda no: {o.value for o in sistem.izinli_islemler(no)}  # noqa: E731
    assert izinli(t4.no) == {"sınıf ver", "ret ver", "tartımı düzelt"}  # Tartıldı
    assert izinli(t2.no) == {"tartımı düzelt", "öde"}                   # Sınıflandırıldı [değer var]
    assert izinli(t5.no) == {"tartımı düzelt"}                          # Sınıflandırıldı [değer yok]
    assert izinli(t3.no) == set()                                       # Reddedildi
    assert izinli(t1.no) == set()                                       # Ödendi


def test_kurallar_tek_adresten_okunur(sistem):
    k = sistem.kurallar()
    assert k["kesinti_orani"] is hakedis.KESINTI_ORANI
    assert k["avans_siniri"] is avans.AVANS_SINIRI


def test_listeler(sistem, saat):
    _, _, t1, t2, t3, t4, t5 = _senaryo(sistem, saat)
    assert [t.no for t in sistem.teslimat_listesi("2026-09-16", "2026-09-16")] == [t5.no]
    assert len(sistem.teslimat_listesi(None, None)) == 5
    odemeler = sistem.odeme_listesi("2026-09-15", "2026-09-15")
    assert [(o.teslimat_no, t.uretici_no) for o, t in odemeler] == [(t1.no, t1.uretici_no)]
    assert len(sistem.avans_listesi("2026-09-15", "2026-09-15")) == 2
    assert [f.tarih for f in sistem.fiyat_gecmisi()] == [G15]


# --- Mimari: "Raporlama yalnızca sorar" (docs/10 §3, H7-S10/S12) ----------------------
_RAPOR = pathlib.Path(fistik.__file__).parent / "merkez" / "rapor.py"
_YAZAN_PORTLAR = {"uretici_ekle", "fiyat_surumu_ekle", "teslimat_ekle", "teslimat_guncelle", "duzeltme_ekle",
                  "stok_yaz", "avans_ekle", "avans_guncelle", "odeme_ekle", "satis_ekle", "alici_ekle", "hepsini_sil"}


def test_stok_raporu(sistem, saat):
    """docs/10 M-09 stokRaporu: sınıf bazında kg (V-17), ret ve sınıf bekleyen stokta değil (INV-07)."""
    _, _, t1, t2, _, _, t5 = _senaryo(sistem, saat)
    r = sistem.stok_raporu()
    assert {k: (s.adet, s.kg) for k, s in r.siniflar.items()} == {
        K.BIRINCI: (1, Decimal("100.0")), K.IKINCI: (1, Decimal("50.0")), K.UCUNCU: (1, Decimal("30.0"))}
    assert r.toplam_kg == Decimal("180.0")
    assert r.siniflar[K.BIRINCI].deger == Decimal("40000.00")   # ödenmiş ürün de depodadır
    assert r.siniflar[K.IKINCI].deger == Decimal("17500.00")
    # fiyatı olmayan ürün 0,00 TL gibi gösterilmez, ayrıca sayılır
    assert [r.siniflar[k].degeri_belirsiz for k in (K.BIRINCI, K.IKINCI, K.UCUNCU)] == [0, 0, 1]
    assert (r.sinif_bekleyen.adet, r.sinif_bekleyen.kg) == (1, Decimal("10.0"))
    assert [t.no for t in r.teslimatlar] == [t1.no, t2.no, t5.no]


def test_stok_raporu_duzeltmeyi_izler_ve_stokla_aynidir(sistem, saat):
    """S-07: düzeltme stoku da değiştirir; rapor M-08 ile aynı kg'ı söyler."""
    _, _, _, t2, *_ = _senaryo(sistem, saat)
    sistem.tartim_duzelt(t2.no, "45.5", "0.0", "kantar sıfırlanmamıştı")
    r = sistem.stok_raporu()
    assert r.siniflar[K.IKINCI].kg == Decimal("45.5")
    assert {k: s.kg for k, s in r.siniflar.items()} == sistem.stok()
    assert r.toplam_kg == sum(t.net_kg for t in r.teslimatlar)  # INV-07


def test_stok_raporu_bos_depo(sistem):
    r = sistem.stok_raporu()
    assert (r.toplam_kg, r.teslimatlar) == (Decimal("0"), [])
    assert list(r.siniflar) == [K.BIRINCI, K.IKINCI, K.UCUNCU]


def test_rapor_depoya_yazmaz():
    agac = ast.parse(_RAPOR.read_text(encoding="utf-8"))
    cagrilar = {d.func.attr for d in ast.walk(agac) if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)}
    assert not cagrilar & _YAZAN_PORTLAR


def test_rapor_hak_edis_kuralini_yeniden_uygulamaz():
    """Kesinti ve hak ediş ödeme kaydından okunur; rapor M-05'i çağırıp yeniden hesaplamaz."""
    agac = ast.parse(_RAPOR.read_text(encoding="utf-8"))
    adlar = set()
    for d in ast.walk(agac):
        if isinstance(d, ast.ImportFrom):
            adlar |= {a.name for a in d.names} | {d.module or ""}
    assert "hakedis" not in adlar
