# Çalışma Varsayımları

**Neden var:** Kabul kriterleri somut değer ister (H5-S23), ama belirsizliklerin hiçbiri henüz müşteri tarafından cevaplanmadı. Hocanın kuralı açık: "LLM'in önerdiği cevap bir gereksinim değil, bir varsayımdır" ve "Sayıları mühendis uydurmaz; paydaşla birlikte belirler" (H4-S22, S23).

Bu yüzden:
- Aşağıdaki her madde **gereksinim değil, geçici çalışma varsayımıdır**. Hepsi bir belirsizliğe (B-xx) bağlıdır ve o belirsizlik kayıtta **AÇIK** kalır.
- Kabul kriterlerinde bu değerler kullanıldığında yanlarına **[V-xx]** etiketi konur.
- Müşteri cevap verdiğinde: cevap belirsizlik kaydına yazılır → varsayım "Doğrulandı" ya da "Değişti" olur → etkilenen kriterler güncellenir.
- Varsayımlar bilerek **en basit** seçeneklerden seçildi; "doğru" oldukları iddia edilmiyor.

| No | Varsayım | Dayandığı belirsizlik | Durum |
|---|---|---|---|
| V-01 | Bir teslimatın birim fiyatı, **tartım anında** geçerli olan günlük fiyattır ve tartımdan sonra değişmez (dondurulur). | B-02, B-12 | Varsayım |
| V-02 | Günlük fiyat **her kalite sınıfı için ayrı** girilir (TL/kg). | B-13 | Varsayım |
| V-03 | O gün için fiyat girilmemişse teslimat **tartılabilir ama fiyatlandırılamaz**; fiyat girilince tartım anının fiyatı yerine **o günün ilk fiyatı** uygulanır. | B-15 | Varsayım |
| V-04 | "Gün" = Türkiye saatiyle takvim günü (00:00:00–23:59:59). | B-16 | Varsayım |
| V-05 | Net ağırlık = brüt − dara. İkisi de kg, **0,1 kg** hassasiyetle girilir. Net > 0 olmalıdır. | B-03, B-04 | Varsayım |
| V-06 | Aynı üretici aynı gün birden çok teslimat yapabilir; her biri **ayrı teslimattır**, sayı sınırı yoktur. | B-01 | Varsayım |
| V-07 | Kalite sınıfları: **1. sınıf, 2. sınıf, 3. sınıf** ve **Ret**. Her teslimat tek sınıf alır. Ret alan teslimat ödenmez ve stoka girmez. | B-07, B-08, B-10 | Varsayım |
| V-08 | Kalite kesintisi ayrı bir kg düşümü olarak **yapılmaz**; kalitenin etkisi yalnızca sınıf fiyatıyla yansır. | B-09 | Varsayım |
| V-09 | Teslimat değeri = net kg × birim fiyat, **kuruşa yuvarlanır** (yarım kuruş yukarı). Para hesapları ondalık (decimal) tiple yapılır, `float` kullanılmaz. | B-37 | Varsayım |
| V-10 | Kesinti tek bir oran olarak tutulur: teslimat değerinin **%2'si** (yalnızca biçim örneği; gerçek kesintiler müşteriden öğrenilecek). | B-20 | Varsayım |
| V-11 | Avans, teslimattan bağımsız olarak üreticiye verilir. Bir üreticinin **açık avans toplamı 50.000 TL'yi aşamaz**. | B-17 | Varsayım |
| V-12 | Ödeme sırası: değer − kesinti = hak ediş; hak edişten açık avans düşülür (en fazla hak ediş kadar). Ödenecek tutar **eksiye düşmez**; kalan avans borç olarak bir sonraki teslimata devreder. | B-18, B-19, B-21 | Varsayım |
| V-13 | Her teslimat **tek seferde** ödenir; kısmi ödeme yoktur. Ödeme sistem dışında (nakit ya da banka) yapılır ve sisteme "ödendi" olarak işlenir. | B-22, B-23, B-24 | Varsayım |
| V-14 | Ödeme yalnızca üreticinin kendisine yapılır. | B-25 | Varsayım |
| V-15 | Yapılmış bir ödeme silinmez; hata varsa **düzeltme kaydı** eklenir. Ödenmiş teslimatın tartımı değiştirilemez. | B-05, B-26 | Varsayım |
| V-16 | Kayıtsız üreticinin teslimatı alınmaz. Üretici TC kimlik no ile benzersizdir. | B-27, B-28 | Varsayım |
| V-17 | Stok kalite sınıfı bazında kg olarak tutulur; teslimat **kalite sınıfı verildiği anda** stoka girer. Stok, satışla azalır (V-20). *(22.12.2026'ya kadar stok çıkışı kapsam dışıydı.)* | B-30, B-31, B-32 | Varsayım |
| V-18 | Kullanıcı rolleri: kantar görevlisi, kalite uzmanı, yönetici, muhasebe. Üretici sistemi doğrudan kullanmaz. | B-34 | Varsayım |
| V-19 | Sistem tek bir alım firması içindir; kooperatife özgü kurallar (ortaklık, aidat) kapsam dışıdır. | B-29 | Varsayım |
| V-20 | Depodan çıkış **satışla** olur. Bir satış tek kalite sınıfı içindir: **kayıtlı bir alıcı** seçilir, kg (0,1 kg hassasiyet) ve pazarlıkla belirlenen TL/kg fiyatı girilir; tutar = kg × fiyat, kuruşa yuvarlanır. **Stoktan fazlası satılamaz.** Alıcı bir kez kaydedilir: ad zorunlu, telefon isteğe bağlıdır; aynı ad (büyük/küçük harf ve boşluk farkı sayılmaz) ikinci kez kaydedilemez. Satış geri alınamaz; tahsilat, iade ve fire kapsam dışıdır. | B-31, B-46 | Varsayım |
