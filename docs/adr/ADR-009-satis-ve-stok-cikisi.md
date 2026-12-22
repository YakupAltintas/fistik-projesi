# ADR-009: Satış ve stok çıkışı

**Durum:** Kabul edildi · 2026-12-22 (ADR-007'nin "stoku yalnızca Teslimat değiştirir" kararını genişletir; B-31'in müşteri onayı bekleniyor)

## Bağlam
- V-17 stok çıkışını kapsam dışı bırakmıştı. Panel denendiğinde satış yapılamadığı ve deponun yalnızca büyüdüğü görüldü.
- ADR-007 bu günü öngörmüştü: "Stok çıkışı kapsama girerse bu karar yeniden değerlendirilmelidir."
- İki satış aynı anda gelirse ikisi de aynı stoku görüp olmayan ürünü satabilir.

## Seçenekler
1. Yeni bir **Satış** modülü (M-13); satış kaydı ve stok düşümü aynı veritabanı işleminde
2. Satışı Teslimat modülüne eksi ağırlıklı bir teslimat olarak eklemek
3. Panelden stok miktarını elle düzeltmek

## Karar
**Seçenek 1.** Stoku iki modül değiştirir: Teslimat (giriş ve tartım düzeltme) ve Satış (çıkış). "Stok eksiye düşemez" kuralı ikisinin de geçtiği tek yerde, M-08 Stok'un `cikar` işlemindedir.

## Gerekçe
- **Seçenek 2 reddedildi:** Satışın üreticisi, tartımı ve hak edişi yoktur; DM-1'e ait olmayan durumlar eklenirdi.
- **Seçenek 3 reddedildi:** Kime, ne kadar, kaça satıldığı kaybolur; INV-07 denetlenemez.

## Sonuçlar
- **Olumlu:** Yazan işlemler birbirini dışladığı için (ADR-004) eşzamanlı iki satış stoku aşamaz (INV-12). Teslimat, ödeme ve avans kuralları değişmedi; kabul testlerinin beklenen değerleri aynı kaldı.
- **Olumlu:** Satış, adı metin olarak değil alıcı numarasını tutar (M-14 Alıcı Kaydı). İlk sürüm adı metin olarak tutuyordu; aynı alıcı her satışta yeniden yazıldığı için farklı yazımlarla bölünüyordu. Eski biçimdeki satışlar açılışta alıcı kaydına bağlanır.
- **Olumsuz:** Ürünü satılmış bir sınıfta, stoku eksiye düşürecek bir tartım düzeltmesi artık reddedilir (`STOK_YETERSIZ`). Stok parti bazında tutulmadığı için hangi teslimatın satıldığı ve satış başına kâr bilinmez.
- **Kapsam dışı kalanlar (B-46):** satış iptali ve iade, alıcıdan tahsilat, fire. HTTP API'sinde satış ucu yoktur; satış panelden yapılır.
