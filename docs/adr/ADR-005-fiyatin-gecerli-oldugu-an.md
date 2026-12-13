# ADR-005: Teslimat fiyatının geçerli olduğu an

**Durum:** Önerildi — müşteri kararı bekleniyor (B-02, B-12, B-15) · 2026-12-07

## Bağlam
- Günlük fiyat gün içinde değişebilir; tartım, kalite sınıflandırması ve ödeme farklı zamanlarda olur. Hangi anın fiyatının geçerli olduğu, her teslimatın tutarını belirler.
- Hocanın kendi örnek belirsizliği: "Tartımdan sonra fiyat değişirse hangi fiyat geçerli?" (H3-S24). Müşteri saati 1'in birinci sorusu.
- Fiyat kararının sözleşmesi: INV-09 (fiyat bir kez bağlanınca değişmez).

## Seçenekler
1. Tartım anındaki fiyat (tartımda dondurulur)
2. Kalite sınıflandırması anındaki fiyat
3. Ödeme anındaki fiyat
4. Teslimat gününün kapanış fiyatı

## Karar (geçici)
**Seçenek 1**, çalışma varsayımı V-01 olarak. Müşterinin cevabıyla değişebilir; değişirse bu kayıt "Yerini ADR-0xx aldı" diye işaretlenir, silinmez.

## Gerekçe
- **Seçenek 2 ve 3 reddedildi (şimdilik):** Üretici tartımda tutarı göremez; ödeme gecikirse fiyat üreticinin aleyhine ya da lehine kayar, bu da tartışma doğurur.
- **Seçenek 4 reddedildi (şimdilik):** Gün kapanmadan hiçbir teslimatın tutarı belli olmaz; gün içi ödeme imkânsızlaşır.
- **Seçenek 1:** Üretici kantarda tutarı bilir; fiyat bir kez bağlanır ve değişmez, tutarlılık kolay korunur.

## Sonuçlar
- **Olumlu:** Fiyat tartışması tartım anında biter; INV-09 basit bir kuraldır.
- **Olumsuz:** Gün içinde fiyat düşerse sabah gelen üretici avantajlı kalır (ya da tersi). O gün fiyat girilmemişse teslimatın fiyatı boş kalır ve sonradan bağlanır (V-03); bu durumda kural "tartım anı" olmaktan çıkar — müşteriye ayrıca sorulmalıdır (B-15). Fiyatın tam değiştiği saniyede tartılan teslimat için sınır kuralı belirsizdir (AC-09).
- **Değişirse etkilenecekler:** M-03 Fiyat Defteri ve M-02 Teslimat (fiyatın bağlandığı an); AC-08 … AC-11; T-DM1-04, 06, 10, 14.
