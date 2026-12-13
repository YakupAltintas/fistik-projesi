"""M-04 Kalite Kuralları.

Gizlediği karar: hangi kalite sınıflarının olduğu (V-07: 1., 2., 3. sınıf ve
Ret) ve (ileride) ölçümlerden sınıfa nasıl gidildiği.
Ret bir sınıf değil, bir sonuçtur (08 §Veri tipi): teslimatı REDDEDILDI yapar.
"""
from __future__ import annotations

from enum import Enum

from . import hatalar


class KaliteSinifi(Enum):
    BIRINCI = "BIRINCI"
    IKINCI = "IKINCI"
    UCUNCU = "UCUNCU"


RET = "RET"


def siniflar() -> list[KaliteSinifi]:
    return list(KaliteSinifi)


def karar_coz(metin: object) -> KaliteSinifi | str:
    """'BIRINCI' | 'IKINCI' | 'UCUNCU' -> KaliteSinifi; 'RET' -> RET.

    Boş -> ZORUNLU_ALAN_EKSIK; başka değer -> GECERSIZ_SINIF (VARSAYIM).
    """
    if metin is None or (isinstance(metin, str) and not metin.strip()):
        raise hatalar.gecersiz(hatalar.ZORUNLU_ALAN_EKSIK, "sinif zorunlu")
    if metin == RET:
        return RET
    if isinstance(metin, str):
        for s in KaliteSinifi:
            if s.value == metin:
                return s
    raise hatalar.gecersiz(hatalar.GECERSIZ_SINIF, "sinif BIRINCI, IKINCI, UCUNCU ya da RET olmalı")
