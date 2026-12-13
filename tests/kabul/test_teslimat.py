"""UC-02 Teslimat ve tartım — AC-04 … AC-10 (S-02, INV-06, INV-09)."""
import pytest

from conftest import ORNEK_FIYATLAR, saat
import kurulum as k


def test_ac04_net_agirlik(sistem):
    u = k.kayitli_uretici(sistem)
    r = sistem.teslimat_tart(u["tc"], "520.0", "20.0")
    assert r.basarili
    t = sistem.teslimat_getir(r.veri["teslimatNo"]).veri
    assert t["durum"] == "TARTILDI"
    assert t["netKg"] == "500.0"


@pytest.mark.parametrize(
    "brut, dara, beklenen_net",
    [
        ("20.0", "20.0", None),     # net 0 — red
        ("20.1", "20.0", "0.1"),    # en küçük geçerli net
        ("500.0", "0.0", "500.0"),  # dara 0 (B-03 sorusu açık)
        ("500.0", "500.1", None),   # dara > brüt
        ("-1.0", "0.0", None),      # negatif
        ("500.05", "0.0", None),    # 0,1 kg'dan hassas
    ],
    ids=["net-0", "net-0.1", "dara-0", "dara>brut", "negatif", "hassas"],
)
def test_ac05_agirlik_sinirlari(sistem, brut, dara, beklenen_net):
    u = k.kayitli_uretici(sistem)
    r = sistem.teslimat_tart(u["tc"], brut, dara)
    if beklenen_net is None:
        assert not r.basarili and r.hata == "GECERSIZ_AGIRLIK"
        # teslimat oluşmaz: üreticinin listesi boş kalır
        assert sistem.uretici_teslimatlari(u["no"]).veri == []
    else:
        assert r.basarili
        assert sistem.teslimat_getir(r.veri["teslimatNo"]).veri["netKg"] == beklenen_net


def test_ac06_kayitsiz_uretici(sistem):
    r = sistem.teslimat_tart("99999999999", "520.0", "20.0")
    assert not r.basarili and r.hata == "URETICI_BULUNAMADI"


def test_ac07_ayni_gun_iki_teslimat(sistem):
    """Dayanak: V-06, B-01 AÇIK (müşteri saati 1, soru 3)."""
    u = k.kayitli_uretici(sistem)
    k.tartilmis_teslimat(sistem, u, "300.0")
    k.tartilmis_teslimat(sistem, u, "200.0")
    liste = sistem.uretici_teslimatlari(u["no"]).veri
    assert [t["netKg"] for t in liste] == ["300.0", "200.0"]


def test_ac08_fiyat_tartimda_dondurulur(saatli_sistem):
    """Dayanak: V-01, B-02 AÇIK. ADR-005."""
    s = saatli_sistem
    u = k.kayitli_uretici(s)
    s.saat_ayarla(saat("09:00:00"))
    k.fiyatlari_gir(s)
    s.saat_ayarla(saat("10:00:00"))
    no = k.tartilmis_teslimat(s, u, "500.0")
    s.saat_ayarla(saat("14:00:00"))
    k.fiyatlari_gir(s, {**ORNEK_FIYATLAR, "BIRINCI": "420.00"})
    s.saat_ayarla(saat("15:00:00"))

    assert s.sinif_ver(no, "BIRINCI").basarili

    t = s.teslimat_getir(no).veri
    assert t["birimFiyatlar"]["BIRINCI"] == "400.00"
    assert t["deger"] == "200000.00"


@pytest.mark.parametrize(
    "tartim_saati, beklenen",
    [
        ("13:59:59", "400.00"),
        pytest.param("14:00:00", "420.00", marks=pytest.mark.skip(
            reason="Müşteri kararı bekliyor: fiyatın değiştiği saniye (AC-09, B-02)")),
        ("14:00:01", "420.00"),
    ],
)
def test_ac09_fiyat_degisim_ani(saatli_sistem, tartim_saati, beklenen):
    s = saatli_sistem
    u = k.kayitli_uretici(s)
    s.saat_ayarla(saat("09:00:00"))
    k.fiyatlari_gir(s)

    def fiyat_degisir():
        s.saat_ayarla(saat("14:00:00"))
        k.fiyatlari_gir(s, {**ORNEK_FIYATLAR, "BIRINCI": "420.00"})

    def tartim():
        s.saat_ayarla(saat(tartim_saati))
        return k.tartilmis_teslimat(s, u, "500.0")

    # Olaylar zaman sırasıyla uygulanır (saat geri alınmaz).
    if tartim_saati < "14:00:00":
        no = tartim()
        fiyat_degisir()
    else:
        fiyat_degisir()
        no = tartim()
    assert s.teslimat_getir(no).veri["birimFiyatlar"]["BIRINCI"] == beklenen


def test_ac10_fiyatsiz_gunde_tartim(saatli_sistem):
    """Dayanak: V-03, B-15 AÇIK."""
    s = saatli_sistem
    u = k.kayitli_uretici(s)
    no = k.tartilmis_teslimat(s, u, "500.0")
    t = s.teslimat_getir(no).veri
    assert t["durum"] == "TARTILDI"
    assert t["birimFiyatlar"] is None


def test_tartim_stoku_degistirmez(sistem):
    """DM-1: 'Tartıldı' durumundaki teslimat stokta değildir (V-17)."""
    u = k.kayitli_uretici(sistem)
    k.fiyatlari_gir(sistem)
    once = k.stok(sistem)
    k.tartilmis_teslimat(sistem, u, "500.0")
    assert k.stok(sistem) == once
