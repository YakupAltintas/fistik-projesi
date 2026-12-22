# Sözleşmeler ve Değişmezler

**Kaynaklar:** Hoare (1969) ön/son koşul · Meyer (1992) sözleşmeyle tasarım · H6-S17…S20.

- **Ön koşul:** İşlemin başlatılabilmesi için doğru olması gerekenler. Sağlanmazsa bu çağıranın hatasıdır, ama kullanıcıya anlamlı bir hata gösterilir (H5 kabul kriteri).
- **Son koşul:** İşlem bitince garanti edilenler. Önceki ve sonraki değerleri ilişkilendirir (`açık avans' = açık avans − düşülen`) ve neredeyse olduğu gibi teste dönüşür.
- **Değişmez:** Sistem hangi işlemi yaparsa yapsın her an doğru kalması gereken kural.
- **Dokunulmayanlar** (frame condition): İşlemin **değiştirmediği** veriler. "Sık atlanan… Agent'lar bazen bir işlemi yaparken ilgisiz verileri de değiştirir; bu satır onu yasaklar." (H6-S20)
- **Ya hep ya hiç (H6-S19):** Bir işlem ya bütün son koşullarını sağlar ya da hiçbir veriyi değiştirmez.

Gösterim: `x'` = işlemden **sonraki** değer, `x` = **önceki** değer. Değerler çalışma varsayımlarına dayanır ([00-calisma-varsayimlari.md](00-calisma-varsayimlari.md)).

---

## Değişmezler

Hocanın tek ipucu (H6-S28 NOT): *"bir üreticiye yapılan toplam ödeme, teslim aldığı ürünün değerinden fazla olamaz."* Diğerlerini kendimiz bulduk; her biri müşteriye "bu kural **her zaman** geçerli mi?" diye sorulacak (MS3).

| No | Değişmez | Neden önemli | Eşzamanlılıkta bozulabilir mi? | Dayanak |
|---|---|---|---|---|
| **INV-01** | Bir üreticiye yapılan toplam ödeme + mahsup edilen toplam avans ≤ o üreticinin ödenmiş teslimatlarının toplam değeri | Hocanın ipucu: üreticiye ürününden fazla para gitmez | Evet | H6-S28, V-12 |
| **INV-02** | Bir teslimatın **en fazla bir** ödeme kaydı vardır | Çift ödeme | **Evet** (iki eşzamanlı "öde") | V-13, AC-23, AC-25 |
| **INV-03** | Ödenecek tutar ≥ 0,00 | Üreticiden para istenmez | Hayır | V-12, AC-21 |
| **INV-04** | 0,00 ≤ bir üreticinin açık avansı ≤ 50.000,00 | Avans sınırı | **Evet** (iki eşzamanlı avans) | V-11, AC-18 |
| **INV-05** | Avans korunumu: toplam verilen avans = açık avans + toplam mahsup edilen avans | Avans "kaybolmaz" ya da kendiliğinden oluşmaz | Evet | V-12 |
| **INV-06** | Her teslimat için net = brüt − dara > 0,0 kg | Anlamsız tartım olmaz | Hayır | V-05 |
| **INV-07** | Her kalite sınıfı için stok = o sınıftaki "Sınıflandırıldı" ve "Ödendi" teslimatların net ağırlıkları toplamı − o sınıftaki satışların kg toplamı | Stok teslimat ve satışlarla tutarlı | Evet (eşzamanlı sınıflandırma / düzeltme / satış) | V-17, V-20 |
| **INV-08** | "Ödendi" teslimatın net ağırlığı, sınıfı, birim fiyatı ve değeri **bir daha değişmez** | Ödenen paranın dayanağı değişmez | Hayır | V-15 |
| **INV-09** | Bir teslimatın birim fiyatı bir kez bağlandıktan sonra değişmez | Fiyat dondurma | Hayır | V-01 |
| **INV-10** | TC kimlik no üreticiler arasında benzersizdir | Mükerrer üretici olmaz | **Evet** (iki eşzamanlı kayıt) | V-16 |
| **INV-11** | Teslimat değeri = net kg × birim fiyat (kuruşa yuvarlanmış); "Reddedildi" teslimatın değeri 0,00 | Değer her zaman yeniden hesaplanabilir | Hayır | V-09 |
| **INV-12** | Hiçbir kalite sınıfının stoku 0,0 kg'ın altına düşmez | Depoda olmayan ürün satılmaz | **Evet** (iki eşzamanlı satış) | V-20 |
| **INV-13** | Alıcı adı alıcılar arasında benzersizdir (harf büyüklüğü ve boşluk farkı sayılmaz) | Bir alıcının satışları ikiye bölünmez | **Evet** (iki eşzamanlı kayıt) | V-20 |

> Hocanın notu (H6-S18): Bazı değişmezler ancak **eşzamanlılıkta** bozulur ve örnek testlerle sınanması çok zordur. Bunlar Hafta 11'de **özellik tabanlı testlerle** (binlerce rastgele işlem dizisi) sınanacak. Tabloda "Evet" olanlar o testlerin öncelikli hedefidir.

### Sıralamaların patlaması (H6-S23): neden INV-02 tehlikede

İki muhasebeci aynı teslimatı aynı anda öder. Her işlem üç adımdır: **oku** (durum ne?) → **kontrol et** (ödenmiş mi?) → **yaz** (ödendi yap, ödeme kaydı ekle).
İki işlemin adımları 6! / (3! · 3!) = **20 farklı sırayla** karışabilir. Sorunlu sıra:

| Adım | Muhasebeci A | Muhasebeci B |
|---|---|---|
| 1 | oku: Sınıflandırıldı | |
| 2 | | oku: Sınıflandırıldı |
| 3 | kontrol: ödenmemiş ✓ | |
| 4 | | kontrol: ödenmemiş ✓ |
| 5 | yaz: Ödendi, ödeme #1 | |
| 6 | | yaz: Ödendi, ödeme #2 ❌ |

**Sonuç:** İki ödeme kaydı → INV-02 ve INV-01 bozulur. **Çözüm** oku-kontrol et-yaz adımlarının tek bir yerde, bölünmez (atomik) yapılmasıdır; bu Hafta 7'deki "derin arayüz" ve Hafta 9'daki ADR'nin konusu olacak.

---

## İşlem sözleşmeleri

### S-01 `uretici_kaydet(tc, ad, telefon)` (UC-01)

| Alan | İçerik |
|---|---|
| **Ön koşul** | `tc` 11 haneli rakam; `ad` ve `telefon` boş değil; `tc` ile kayıtlı üretici yok |
| **Son koşul** | Yeni üretici var; `uretici_sayisi' = uretici_sayisi + 1`; yeni bir üretici no döner |
| **Değişmezler** | INV-10 |
| **Dokunulmayanlar** | Diğer üreticiler, teslimatlar, avanslar |
| **Ön koşul bozulursa** | `GECERSIZ_TC`, `ZORUNLU_ALAN_EKSIK`, `URETICI_ZATEN_KAYITLI`; hiçbir şey değişmez |

### S-02 `teslimat_tart(uretici_no, brut, dara)` (UC-02)

| Alan | İçerik |
|---|---|
| **Ön koşul** | Üretici kayıtlı; `brut > dara ≥ 0`; ikisi de 0,1 kg hassasiyetinde |
| **Son koşul** | Yeni teslimat `durum = TARTILDI`, `net = brut − dara`, `tartim_zamani = şimdi`; o an geçerli günlük fiyat varsa `birim_fiyat` = o fiyat, yoksa boş |
| **Değişmezler** | INV-06, INV-09 |
| **Dokunulmayanlar** | Üreticinin diğer teslimatları, stok, avanslar, fiyatlar |
| **Ön koşul bozulursa** | `URETICI_BULUNAMADI`, `GECERSIZ_AGIRLIK`, `ZORUNLU_ALAN_EKSIK` (ağırlık boş; H11 boş alan kuralı); teslimat oluşmaz |

### S-03 `gunluk_fiyat_gir(tarih, fiyat_1, fiyat_2, fiyat_3)` (UC-03)

| Alan | İçerik |
|---|---|
| **Ön koşul** | Üç sınıfın fiyatı da var; her biri ≥ 0,01 ve kuruş hassasiyetinde |
| **Son koşul** | Bu andan sonraki tartımlar bu fiyatları alır. O gün **fiyatsız** tartılmış teslimatlara bu fiyatlar bağlanır; bunlardan sınıflandırılmış olanların değeri hesaplanır |
| **Değişmezler** | INV-09, INV-11 |
| **Dokunulmayanlar** | **Fiyatı zaten bağlanmış teslimatlar** (fiyat dondurma), başka günlerin fiyatları, ödemeler |
| **Ön koşul bozulursa** | `GECERSIZ_FIYAT`, `EKSIK_SINIF_FIYATI`; hiçbir fiyat kaydedilmez |

### S-04 `sinif_ver(teslimat_no, sinif | RET)` (UC-04)

| Alan | İçerik |
|---|---|
| **Ön koşul** | Teslimat `TARTILDI` durumunda |
| **Son koşul (sınıf)** | `durum' = SINIFLANDIRILDI`; `sinif' = sinif`; fiyat varsa `deger' = net × birim_fiyat(sinif)` (kuruşa yuvarlanmış); `stok'(sinif) = stok(sinif) + net` |
| **Son koşul (RET)** | `durum' = REDDEDILDI`; `deger' = 0,00`; stok değişmez |
| **Değişmezler** | INV-07, INV-11 |
| **Dokunulmayanlar** | Diğer teslimatlar, diğer sınıfların stoku, fiyatlar, avanslar |
| **Ön koşul bozulursa** | `GECERSIZ_DURUM`, `GECERSIZ_SINIF`, `ZORUNLU_ALAN_EKSIK` (sınıf boş; H11 boş alan kuralı); teslimat ve stok değişmez |

### S-05 `avans_ver(uretici_no, tutar)` (UC-05)

| Alan | İçerik |
|---|---|
| **Ön koşul** | Üretici kayıtlı; `tutar ≥ 0,01`; `acik_avans + tutar ≤ 50.000,00` |
| **Son koşul** | `acik_avans' = acik_avans + tutar`; yeni avans kaydı `ACIK` durumunda. Aynı istek kimliğiyle ikinci istek gelirse ilk sonuç döner, yeni kayıt oluşmaz |
| **Değişmezler** | INV-04, INV-05 |
| **Dokunulmayanlar** | Diğer üreticilerin avansları, teslimatlar |
| **Ön koşul bozulursa** | `URETICI_BULUNAMADI`, `GECERSIZ_TUTAR`, `ZORUNLU_ALAN_EKSIK` (tutar boş; H11 boş alan kuralı), `AVANS_SINIRI_ASILDI`; açık avans değişmez |

### S-06 `odeme_yap(teslimat_no)` (UC-06) — en kritik işlem

| Alan | İçerik |
|---|---|
| **Ön koşul** | Teslimat `SINIFLANDIRILDI` durumunda ve değeri hesaplanmış |
| **Son koşul** | `kesinti = yuvarla(deger × %2)`; `hak_edis = deger − kesinti`; `dusulen_avans = min(acik_avans, hak_edis)`; `odenecek = hak_edis − dusulen_avans`; `acik_avans' = acik_avans − dusulen_avans`; `durum' = ODENDI`; tek bir ödeme kaydı (değer, kesinti, hak ediş, düşülen avans, ödenecek) |
| **Değişmezler** | INV-01, INV-02, INV-03, INV-04, INV-05, INV-08 |
| **Dokunulmayanlar** | Teslimatın net ağırlığı, sınıfı, birim fiyatı ve değeri; stok; **diğer üreticilerin** avansları; aynı üreticinin diğer teslimatları |
| **Ya hep ya hiç** | Ödeme kaydı, avans düşümü ve durum değişikliği **birlikte** olur ya da hiçbiri olmaz |
| **Ön koşul bozulursa** | `GECERSIZ_DURUM`, `DEGER_HESAPLANMADI`, `ZATEN_ODENDI`; hiçbir şey değişmez |

### S-07 `tartim_duzelt(teslimat_no, brut, dara, gerekce)` (UC-07)

| Alan | İçerik |
|---|---|
| **Ön koşul** | Teslimat `TARTILDI` ya da `SINIFLANDIRILDI` durumunda; `gerekce` boş değil; `brut > dara ≥ 0` |
| **Son koşul** | `net' = brut − dara`; sınıflandırılmışsa `deger'` yeniden hesaplanır ve `stok'(sinif) = stok(sinif) − net + net'`; iz kaydına (eski net, yeni net, gerekçe, kişi, zaman) eklenir |
| **Değişmezler** | INV-06, INV-07, INV-08, INV-11 |
| **Dokunulmayanlar** | Teslimatın durumu, sınıfı ve birim fiyatı; diğer teslimatlar; avanslar |
| **Ön koşul bozulursa** | `GECERSIZ_DURUM`, `ZORUNLU_ALAN_EKSIK` (gerekçe ya da ağırlık boş), `GECERSIZ_AGIRLIK`; hiçbir şey değişmez *(Hafta 10'da düzeltildi: önceki `GEREKCE_EKSIK` sözleşme taslağıyla çelişiyordu — [16](16-gelistirme-gunlugu.md) B-G1)* |

---

## S-08 Satış yap (`satis_yap`)

| | |
|---|---|
| **Ön koşul** | `aliciNo` kayıtlı bir alıcı; `istekKimligi` boş değil; `sinif` BIRINCI, IKINCI ya da UCUNCU; `kg` > 0 ve 0,1 kg hassasiyetinde; `birimFiyat` > 0 ve kuruş hassasiyetinde; `stok(sinif) ≥ kg` |
| **Son koşul** | `tutar = yuvarla(kg × birimFiyat)`; `stok'(sinif) = stok(sinif) − kg`; bir satış kaydı eklenir |
| **Değişmezler** | INV-07, INV-12 |
| **Dokunulmayanlar** | Teslimatlar, avanslar, ödemeler ve öteki sınıfların stoku |
| **Ön koşul bozulursa** | `ALICI_BULUNAMADI`, `ZORUNLU_ALAN_EKSIK`, `GECERSIZ_SINIF`, `GECERSIZ_AGIRLIK`, `GECERSIZ_FIYAT`, `STOK_YETERSIZ`; hiçbir şey değişmez |
| **Tekrar** | Aynı istek kimliği ve aynı bilgiler: ilk satış döner. Aynı kimlik, farklı bilgiler: `ISTEK_KIMLIGI_KULLANILDI` |

S-07'ye ek (V-20): düzeltme stoku eksiye düşürecekse `STOK_YETERSIZ` ile reddedilir.

---

## S-09 Alıcı kaydet (`alici_kaydet`)

| | |
|---|---|
| **Ön koşul** | `ad` boş değil; aynı adla alıcı yok (karşılaştırmada Türkçe büyük/küçük harf ve fazla boşluk farkı sayılmaz) |
| **Son koşul** | Yeni alıcı numara alır; ad fazla boşlukları atılarak saklanır; `telefon` boş olabilir |
| **Değişmezler** | INV-13 |
| **Dokunulmayanlar** | Satışlar ve stok |
| **Ön koşul bozulursa** | `ZORUNLU_ALAN_EKSIK`, `ALICI_ZATEN_KAYITLI`; hiçbir şey değişmez |

---

## Sözleşmeden teste

Hocanın notu: son koşullar neredeyse olduğu gibi teste dönüşür. Örnek (S-06, AC-20 değerleriyle):

| Önce | İşlem | Sonra (son koşul) |
|---|---|---|
| deger = 200.000,00 · acik_avans = 10.000,00 · durum = SINIFLANDIRILDI | `odeme_yap` | kesinti = 4.000,00 · hak_edis = 196.000,00 · dusulen = 10.000,00 · odenecek = 186.000,00 · acik_avans' = 0,00 · durum' = ODENDI · ödeme kaydı sayısı = 1 |

Dokunulmayanlar da test edilir: işlemden önce başka bir üreticinin açık avansı 7.000,00 ise sonra da 7.000,00 olmalıdır.
