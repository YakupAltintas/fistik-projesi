"""K-05 Saat — merkezin Saat portunun gerçekleştirmeleri.

Gizlediği karar: şu anki zamanın nereden alındığı.
  * SistemSaati: işletim sisteminin saati, Türkiye saatine çevrilmiş.
  * AyarlanabilirSaat: yalnızca test modunda; `PUT /_test/saat` ile ayarlanır.
    VARSAYIM: Ayarlanan an DONDURULUR (kendiliğinden ilerlemez); böylece aynı
    testteki işlemler belirlenimli olur. Ayarlanmamışsa sistem saati kullanılır.
"""
from __future__ import annotations

import threading
from datetime import datetime

from fistik.merkez import takvim


class SistemSaati:
    def simdi(self) -> datetime:
        return datetime.now(takvim.TURKIYE)


class AyarlanabilirSaat:
    def __init__(self) -> None:
        self._kilit = threading.Lock()
        self._sabit: datetime | None = None
        self._sistem = SistemSaati()

    def ayarla(self, an: datetime | None) -> None:
        with self._kilit:
            self._sabit = takvim.turkiye_saatine(an) if an is not None else None

    def simdi(self) -> datetime:
        with self._kilit:
            sabit = self._sabit
        return sabit if sabit is not None else self._sistem.simdi()
