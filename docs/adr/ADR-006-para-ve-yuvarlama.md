# ADR-006: Para tutarlarının gösterimi ve yuvarlama

**Durum:** Kabul edildi (yuvarlamanın yapıldığı kalem müşteri kararı bekliyor, B-37) · 2026-12-07

## Bağlam
- Sistemin en önemli kalite niteliği para hesabının kuruşu kuruşuna doğru olması (KS-01).
- İkili kayan noktalı sayılar (`float`) 0,1 gibi ondalık değerleri tam gösteremez; toplamlarda kuruş kaymaları oluşur. Agent'lar varsayılan olarak `float` kullanma eğilimindedir.
- Ağırlık 0,1 kg hassasiyetinde, fiyat kuruş hassasiyetinde; çarpım (ör. 10,1 × 300,05 = 3.030,505) yuvarlama gerektirir (AC-22).

## Seçenekler
1. `float` (kayan noktalı sayı)
2. Tam sayı kuruş (`int`, 1 TL = 100)
3. `Decimal`, kuruşa yuvarlama (yarım yukarı), her kalem ayrı yuvarlanır
4. `Decimal`, ara sonuçlar yuvarlanmaz, yalnızca ödenecek tutar yuvarlanır

## Karar
**Seçenek 3.** Para ve ağırlık M-12'de değer tipleridir: para 2 basamak, ağırlık 1 basamak `Decimal`. Teslimat değeri ve kesinti ayrı ayrı kuruşa yuvarlanır (`ROUND_HALF_UP`); hak ediş ve ödenecek tutar yuvarlanmış kalemlerden çıkarılır.

## Gerekçe
- **Seçenek 1 reddedildi:** Kuruş kaymaları INV-01 ve INV-05 gibi eşitlik değişmezlerini bozar; KS-01'i karşılayamaz.
- **Seçenek 2 reddedildi:** Doğru ama çarpımda (kg × TL/kg) ara birimler karışır; 0,1 kg ile kuruşun çarpımı için ayrıca ölçek yönetmek gerekir. `Decimal` aynı doğruluğu daha okunur verir.
- **Seçenek 4 reddedildi (şimdilik):** Dökümdeki kalemlerin toplamı ödenecek tutara kuruşu kuruşuna eşit çıkmayabilir; üreticiye gösterilen döküm kendi içinde tutarsız görünür.

## Sonuçlar
- **Olumlu:** Dökümdeki her kalem kendi içinde tutarlıdır (değer − kesinti = hak ediş); eşitlik değişmezleri test edilebilir.
- **Olumsuz:** Her kalem ayrı yuvarlandığı için toplu hesapla kuruş farkı çıkabilir; müşteri "yuvarlama toplamda yapılır" derse (B-37) bu kayıt değişir. API'de tutarların metin mi sayı mı gönderileceği arayüz sözleşmesine bağlıdır; JSON'da sayı olarak gönderilirse istemci tarafında yeniden `float`'a dönüşme riski vardır (Hyrum, bkz. [12-c4-ve-arayuz.md](../12-c4-ve-arayuz.md)).
