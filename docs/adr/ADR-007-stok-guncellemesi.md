# ADR-007: Stokun güncellenme yolu

**Durum:** Kabul edildi · 2026-12-07 · Stok çıkışı için [ADR-009](ADR-009-satis-ve-stok-cikisi.md) genişletti

## Bağlam
- Stok, kalite sınıfı bazında kg olarak tutuluyor (V-17); teslimat sınıflandırıldığında artıyor, tartım düzeltilince yeniden hesaplanıyor.
- Değişmez INV-07: her sınıfın stoku, o sınıftaki geçerli teslimatların net ağırlıkları toplamına eşit olmalı.
- Hafta 8'deki olay güdümlü stil bir seçenek olarak masada (Stok, "teslimat sınıflandırıldı" olayını dinler).

## Seçenekler
1. Teslimat modülü, sınıflandırma ve düzeltme işleminin **içinde** Stok'u doğrudan çağırır (aynı veritabanı işlemi)
2. Teslimat bir olay yayınlar; Stok olayı dinleyip kendini günceller (gözlemci / olay güdümlü)
3. Stok hiç tutulmaz; her sorguda teslimatlardan hesaplanır
4. Raporlama stoku kendisi hesaplar

## Karar
**Seçenek 1.** Stoku yalnızca M-02 Teslimat değiştirir, aynı işlemin içinde.

## Gerekçe
- **Seçenek 2 reddedildi:** Olay kaybolur ya da iki kez işlenirse INV-07 bozulur; "bu olaydan sonra ne oldu?" tek yerde yazılı olmaz (H8-S13). Tek programda bu karmaşıklığa gerek yok.
- **Seçenek 3 reddedildi (şimdilik):** En tutarlı seçenek; ancak stok çıkışları (B-31) ve fire eklenirse stok yalnızca teslimatlardan hesaplanamaz hâle gelir. Yine de INV-07 testinde **kâhin** (beklenen değeri üreten bağımsız hesap) olarak kullanılacak.
- **Seçenek 4 reddedildi:** Raporlama kural uygulamaz (H7); hesabın iki yerde yapılması sıkı bağlaşımdır.

## Sonuçlar
- **Olumlu:** Teslimat ve stok aynı işlemde değişir; INV-07 tek yerde korunur.
- **Olumsuz:** Teslimat modülü Stok'a bağımlıdır; stokla ilgili yeni bir tepki (ör. depo sorumlusuna bildirim) eklemek Teslimat'a dokunmayı gerektirir. Stok çıkışı kapsama girerse (B-31) bu karar yeniden değerlendirilmelidir.
