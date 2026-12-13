"""M-02 DM-1 geçiş tablosu (beyaz kutu)."""
import pytest

from fistik.merkez import hatalar
from fistik.merkez.hatalar import IsHatasi
from fistik.merkez.teslimat import GECISLER, Olay, TeslimatDurumu as D, gecis_hedefi


def test_karar_verilmis_gecis_sayisi():
    # docs/08: 7 hücrede karar verilmiş geçiş (iptal/itiraz sözleşmede yok)
    assert len(GECISLER) == 7


@pytest.mark.parametrize("durum", [D.REDDEDILDI, D.ODENDI])
@pytest.mark.parametrize("olay", list(Olay))
def test_son_durumlardan_cikis_yok(durum, olay):
    with pytest.raises(IsHatasi) as e:
        gecis_hedefi(durum, olay)
    beklenen = hatalar.ZATEN_ODENDI if (durum, olay) == (D.ODENDI, Olay.ODE) else hatalar.GECERSIZ_DURUM
    assert e.value.kod == beklenen


def test_tartildi_odenemez():
    with pytest.raises(IsHatasi) as e:
        gecis_hedefi(D.TARTILDI, Olay.ODE)
    assert e.value.kod == hatalar.GECERSIZ_DURUM


def test_siniflandirilmis_yeniden_siniflandirilamaz():
    for olay in (Olay.SINIF_VER, Olay.RET_VER):
        with pytest.raises(IsHatasi):
            gecis_hedefi(D.SINIFLANDIRILDI, olay)
