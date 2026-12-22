# Kalite Senaryoları

**Biçim (H5-S24/S25; Bass, Clements, Kazman'ın altı parçasından dörde sadeleştirilmiş):**
**Ne zaman?** · **Ne olunca?** · **Sistem ne yapmalı?** · **Ne kadar iyi?**

- Ölçü oranla verilir (%95, %99); "her zaman" gerçekçi değildir. Bu oranlar Hafta 12'de SLO olarak geri dönecek.
- Hocanın uyarısı (H8-S19): "Kalite niteliklerini siz yazmazsanız agent atlar."
- **Bütün sayılar varsayımdır.** Hocanın son müşteri saati (H8) bunları sormak içindir: "Ne kadar, ne sıklıkta, ne kadar hızlı?" (B-35, B-36). Aşağıdaki değerler o soruların taslak cevaplarıdır.
- Hangi üç niteliğin en önemli olduğuna müşteri karar verecek (H8-S28 ödevi); aşağıdaki sıralama bizim önerimizdir.

| No | Nitelik (ISO/IEC 25010) | Ne zaman? | Ne olunca? | Sistem ne yapmalı? | Ne kadar iyi? | Belirsizlik |
|---|---|---|---|---|---|---|
| KS-01 | **İşlevsel uygunluk** (doğruluk) | Her ödeme hesaplamasında | Muhasebe bir teslimatın ödemesini onaylar | Değer, kesinti, avans mahsubu ve ödenecek tutarı kabul kriterlerindeki kurallara göre hesaplar | Örnek setindeki **ödemelerin %100'ü** kuruşu kuruşuna doğru | B-20, B-21, B-37 |
| KS-02 | **Güvenilirlik** (bütünlük) | Hasat yoğunluğunda | Aynı teslimat için iki ödeme isteği aynı anda gelir | Yalnızca birini işler, diğerini "zaten ödendi" ile reddeder | Eşzamanlı ödeme denemelerinin **%100'ünde** tek ödeme kaydı | — |
| KS-03 | **Performans verimliliği** | Hasadın en yoğun gününde (taslak: günde 300 teslimat) | Kantar görevlisi tartımı kaydeder | Net ağırlığı hesaplar, teslimat no ve makbuz döner | Tartım kayıtlarının **%95'i 2 saniye** içinde tamamlanır | B-35 |
| KS-04 | **Güvenilirlik** (kesintiye dayanıklılık) | Kantarda internet ya da sunucu bağlantısı koptuğunda | Görevli yeni bir tartım yapmak ister | *(B-36 AÇIK)* Seçenek A: tartımı yerel olarak kaydeder, bağlantı gelince eşitler. Seçenek B: tartımı reddeder, kâğıt makbuza geçilir | A seçilirse: bağlantı geldikten sonra **1 dakika içinde** eşitleme, kayıp tartım **0** | B-36 |
| KS-05 | **Güvenlik** (gizlilik ve yetki) | Her istekte | Bir kullanıcı yetkisi olmayan bir işlem yapmaya çalışır (ör. kantar görevlisi ödeme onaylar) | İşlemi reddeder ve denemeyi kaydeder | Yetkisiz işlemlerin **%100'ü** reddedilir; TC kimlik no ve telefon kayıtlarda (log) **maskelenmiş** görünür | B-34, KVKK |
| KS-06 | **Güvenlik** (hesap verebilirlik) | Ödenmemiş bir teslimatın tartımı düzeltildiğinde | Görevli düzeltme kaydeder | Eski değeri, yeni değeri, gerekçeyi, kişiyi ve zamanı saklar | Düzeltmelerin **%100'ünün** izi raporda görülebilir | B-05 |
| KS-07 | **Bakım yapılabilirlik** | Sezon başında | Müşteri kesinti oranını ya da avans kuralını değiştirir | Değişiklik yalnızca ilgili kural modülünde yapılır | Değişiklik **tek modüle** dokunur ve mevcut testlerin tamamı geçmeye devam eder | Hafta 7, değişiklik talebi |
| KS-08 | **Kullanılabilirlik** | Hasat döneminde işe yeni başlayan kantar görevlisi | Yardım almadan ilk tartımını yapar | Ekran tartımı adım adım yönlendirir | Yeni görevlilerin **%90'ı** ilk tartımı **3 dakika** içinde yardım almadan tamamlar | B-34 |

## Önerilen öncelik (müşteriye sorulacak)

1. **KS-01 İşlevsel uygunluk:** Sistem para hesaplıyor; yanlış ödeme hem üreticiye hem firmaya zarar verir.
2. **KS-02 / KS-04 Güvenilirlik:** Çift ödeme olmamalı; kantar hasatta durmamalı.
3. **KS-05 Güvenlik:** Üreticinin TC kimlik no, IBAN ve telefonu kişisel veridir (KVKK).

## Ödünleşim notu (Hafta 8'de ADR'ye dönüşecek)

KS-04'te Seçenek A (çevrimdışı tartım) **güvenilirliği** artırır ama yeni bir risk getirir: bağlantı yokken aynı teslimat iki cihazda kaydedilebilir ya da fiyat güncel olmayabilir (KS-01, KS-02 ile çatışır). Hocanın zinciri (H8-S24): kalite senaryosu → mimari karar → yeni risk → yeni senaryo.
