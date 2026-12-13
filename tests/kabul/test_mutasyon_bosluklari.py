"""Hafta 11 mutasyon analizinin gösterdiği boşluklar (docs/16-gelistirme-gunlugu.md §7).

Bağımsızlık notu: Mutantlar yalnızca NEREYE bakmamız gerektiğini gösterdi. Her testin
beklenen değeri kodla değil, aşağıda adı geçen spesifikasyon satırıyla yazıldı. Kodda
olup spesifikasyonda olmayan davranışlar (ör. boş tutarın hangi hata koduyla
reddedileceği) burada test EDİLMEDİ; onlar §7'de açık karar olarak duruyor.
"""
import pytest

from conftest import ORNEK_FIYATLAR, saat
import kurulum as k


# --- S-01 ön koşulu: "ad ve telefon boş değil" (09), sözleşme 422 ZORUNLU_ALAN_EKSIK (12) ---
@pytest.mark.parametrize("alan", ["ad", "telefon"])
@pytest.mark.parametrize("bos", ["", "   "], ids=["bos", "bosluk"])
def test_s01_ad_ve_telefon_zorunlu(sistem, alan, bos):
    tc = k.yeni_tc()
    girdi = {"ad": "Ahmet Yılmaz", "telefon": "05321234567", alan: bos}

    r = sistem.uretici_kaydet(tc, girdi["ad"], girdi["telefon"])

    assert not r.basarili and r.http_kodu == 422 and r.hata == "ZORUNLU_ALAN_EKSIK"
    # "hiçbir şey değişmez": üretici oluşmadı
    assert sistem.uretici_getir(tc).hata == "URETICI_BULUNAMADI"


# --- Kayıtlı olmayan üretici: genel kural "404 kayıt yok" + yoldaki kaynak önce (12 §4) ---
YOK_URETICI = "987654321"


def test_olmayan_ureticinin_teslimatlari(sistem):
    r = sistem.uretici_teslimatlari(YOK_URETICI)
    assert not r.basarili and r.http_kodu == 404 and r.hata == "URETICI_BULUNAMADI"


def test_olmayan_ureticiye_avans_verilemez(sistem):
    """S-05 ön koşulu "üretici kayıtlı"; sözleşme satırına Hafta 11'de eklendi (12 §4)."""
    r = sistem.avans_ver(YOK_URETICI, "1000.00", k.istek_kimligi())
    assert not r.basarili and r.http_kodu == 404 and r.hata == "URETICI_BULUNAMADI"


# --- Günlük fiyat getir: GET /fiyatlar/{tarih} → 200 {tarih, fiyatlar} · 404 FIYAT_BULUNAMADI ---
def test_girilen_fiyat_okunur(sistem):
    k.fiyatlari_gir(sistem)
    r = sistem.fiyatlar_getir(sistem.gun)
    assert r.basarili and r.http_kodu == 200
    assert r.veri["tarih"] == sistem.gun
    assert r.veri["fiyatlar"] == ORNEK_FIYATLAR


def test_fiyati_olmayan_gun(sistem):
    k.fiyatlari_gir(sistem)  # başka bir günün fiyatı olması sonucu değiştirmemeli
    r = sistem.fiyatlar_getir("2026-09-14")
    assert not r.basarili and r.http_kodu == 404 and r.hata == "FIYAT_BULUNAMADI"


def test_ayni_gun_ikinci_fiyat_girisi_gecerli_olani_yeniler(sistem):
    """Sözleşme: "PUT aynı günün fiyat sürümünü yeniler" (12 §4)."""
    k.fiyatlari_gir(sistem)
    yeni = {"BIRINCI": "410.00", "IKINCI": "355.00", "UCUNCU": "305.00"}
    k.fiyatlari_gir(sistem, yeni)
    assert sistem.fiyatlar_getir(sistem.gun).veri["fiyatlar"] == yeni


# --- V-04: "Gün" = Türkiye saatiyle takvim günü (00:00:00–23:59:59) ---
@pytest.mark.parametrize(
    "an, fiyat_alir",
    [
        (saat("23:30:00"), True),                       # günün son saati, hâlâ 15 Eylül
        ("2026-09-15T20:30:00+00:00", True),            # aynı an, UTC ile yazılmış
        ("2026-09-16T00:30:00+03:00", False),           # ertesi gün: 16 Eylül'ün fiyatı yok
    ],
    ids=["tr-23.30", "utc-20.30", "ertesi-gun-00.30"],
)
def test_v04_gun_siniri_turkiye_saati(saatli_sistem, an, fiyat_alir):
    s = saatli_sistem
    u = k.kayitli_uretici(s)
    k.fiyatlari_gir(s)  # 15 Eylül, saat 08:00

    assert s.saat_ayarla(an)
    no = k.tartilmis_teslimat(s, u, "500.0")

    beklenen = ORNEK_FIYATLAR if fiyat_alir else None
    assert s.teslimat_getir(no).veri["birimFiyatlar"] == beklenen


# --- S-06: dusulen = min(acik_avans, hak_edis); acik' = acik − dusulen — İKİ ayrı avansla ---
def test_s06_birden_cok_acik_avans_hak_edisi_asinca(sistem):
    """Değer 5.000,00 (12,5 kg × 400,00) → hak ediş 4.900,00; açık avans 3.000 + 3.000."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    k.avans_ver(sistem, u, "3000.00")
    k.avans_ver(sistem, u, "3000.00")
    no = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")

    r = sistem.odeme_yap(no, k.istek_kimligi())

    assert r.basarili
    assert (r.veri["hakEdis"], r.veri["dusulenAvans"], r.veri["odenecek"]) == \
        ("4900.00", "4900.00", "0.00")
    assert k.acik_avans(sistem, u) == "1100.00"


def test_s06_iki_odemeyle_iki_avans_kapanir(sistem):
    """Kalan avans bir sonraki teslimata devreder (V-12); ikinci ödemede biter."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    k.avans_ver(sistem, u, "3000.00")
    k.avans_ver(sistem, u, "3000.00")
    ilk = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")
    ikinci = k.siniflandirilmis_teslimat(sistem, u, "12.5", "BIRINCI")
    assert sistem.odeme_yap(ilk, k.istek_kimligi()).basarili

    r = sistem.odeme_yap(ikinci, k.istek_kimligi())

    assert (r.veri["dusulenAvans"], r.veri["odenecek"]) == ("1100.00", "3800.00")
    assert k.acik_avans(sistem, u) == "0.00"
