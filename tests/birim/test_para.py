"""M-12 Para ve Ağırlık, M-05 Hak Ediş: yuvarlama ve biçim (ADR-006)."""
from decimal import Decimal

import pytest

from fistik.merkez import hakedis, para


@pytest.mark.parametrize("metin, beklenen", [
    ("500.0", Decimal("500.0")), ("0", Decimal("0")), ("-1.0", Decimal("-1.0")),
    ("-0.0", Decimal("0")), ("12345678901234567890.5", Decimal("12345678901234567890.5")),
])
def test_ondalik_coz_gecerli(metin, beklenen):
    assert para.ondalik_coz(metin) == beklenen


@pytest.mark.parametrize("metin", ["", " 1", "1 ", "1e2", "NaN", "inf", "1,5", "+1", ".5", "5.", None, 5, "1" * 41])
def test_ondalik_coz_gecersiz(metin):
    assert para.ondalik_coz(metin) is None


def test_basamak_uygun():
    assert para.basamak_uygun(Decimal("500.0"), para.ONDA_BIR_KG)
    assert para.basamak_uygun(Decimal("500.00"), para.ONDA_BIR_KG)
    assert not para.basamak_uygun(Decimal("500.05"), para.ONDA_BIR_KG)
    assert not para.basamak_uygun(Decimal("400.005"), para.KURUS)


def test_yarim_yukari_ve_float_tuzagi():
    assert hakedis.teslimat_degeri(Decimal("10.1"), Decimal("300.45")) == Decimal("3034.55")
    assert hakedis.teslimat_degeri(Decimal("10.1"), Decimal("300.05")) == Decimal("3030.51")
    assert hakedis.hak_edis(Decimal("3034.55")) == (Decimal("60.69"), Decimal("2973.86"))
    assert hakedis.hak_edis(Decimal("200000.00")) == (Decimal("4000.00"), Decimal("196000.00"))


def test_metin_bicimleri():
    assert para.para_metni(Decimal("186000")) == "186000.00"
    assert para.para_metni(Decimal("-0.00")) == "0.00"
    assert para.agirlik_metni(Decimal("500")) == "500.0"
    assert para.agirlik_metni(Decimal("0.10")) == "0.1"


def test_float_kullanilmiyor():
    """Merkez ve kenar kodunda float tipi ya da kayan noktali sabit kullanilmaz (ADR-006)."""
    import ast
    import pathlib
    kok = pathlib.Path(para.__file__).parents[1]
    for dosya in kok.rglob("*.py"):
        for d in ast.walk(ast.parse(dosya.read_text(encoding="utf-8"))):
            assert not (isinstance(d, ast.Name) and d.id == "float"), dosya.name
            assert not (isinstance(d, ast.Constant) and isinstance(d.value, float)), dosya.name
