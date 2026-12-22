# Kara Kutu Doğrulama Paketi

**Hocanın beklentisi (H9-S26 NOT):** "Kabul kriterlerinden ve durum makinelerinden türetilmiş, arayüz sözleşmesi üzerinden çalışacak biçimde yazılmış kara kutu testleri. Testlerin henüz çalışan bir sisteme karşı çalıştırılması gerekmez; Blok IV'te güçlendirilecekler."

**Kod:** [../tests/kabul/](../tests/kabul/) — pytest + Hypothesis. Çalışan sistem yokken bütün testler **atlanır** (skip); `FISTIK_SUT_URL` ortam değişkeni verilince sisteme karşı koşar.

---

## 0. Kurallar

1. **Kâhin spesifikasyondur, kod değil.** Beklenen her değer kabul kriterlerinden ([06](06-kabul-kriterleri.md)), durum makinelerinden ([08](08-durum-makineleri.md)) ya da değişmezlerden ([09](09-sozlesmeler-degismezler.md)) elle hesaplandı. Hiçbir beklenen değer "kod ne döndürüyorsa" diye yazılmadı (H10: kâhin bağımsız olmalı).
2. **Koddan önce yazıldı.** Ürün kodu henüz yok; bu paket kod yazılırken değiştirilmeyecek. Bir test kırılırsa önce spesifikasyona bakılır (README, bağımsız doğrulama kuralı 3).
3. **Kara kutu:** Testler yalnızca dışarıdan gözlenebilen davranışa bakar (cevaplar, hata kodları, sorgu sonuçları). Veritabanına, iç sınıflara, log'lara bakmaz.
4. **Hata mesajına bakılmaz,** yalnızca hata koduna (Hyrum, [12](12-c4-ve-arayuz.md) §5).
5. **Reddedilen her işlemde "durum değişmez" de sınanır** (H5-S21).
6. **"?" hücreleri test edilmez,** "müşteri kararı bekliyor" gerekçesiyle atlanır; karar gelince test yazılır.

---

## 1. Paketin yapısı: sürücü katmanı

Gerçek arayüz sözleşmesi elimizde olmadığı için testler sözleşmeye **doğrudan** değil, bir **sürücü** üzerinden bağlanır:

```
test dosyaları  ──►  Surucu (soyut işlemler: uretici_kaydet, teslimat_tart, odeme_yap …)
                          │
                          └──►  HttpSurucu  ──►  taslak sözleşme (12-c4-ve-arayuz.md §4)  ──►  sistem
```

- Testler "üreticiyi kaydet, teslimatı tart, öde" gibi **iş dilinde** yazılır.
- Hocanın sözleşmesi gelince yalnızca `HttpSurucu` (URL'ler, alan adları, hata kodu eşlemesi) değişir; testlerin kendisi ve beklenen değerler değişmez.
- Bu, Hafta 7'deki bilgi gizlemenin test paketine uygulanmasıdır: "sözleşmenin biçimi" kararı tek bir modülde saklandı.

**Test kancaları (taslak):** Testlerin birbirinden bağımsız olması için sistemin test ortamında iki kanca sunması gerekir: `POST /_test/sifirla` (bütün veriyi temizle) ve `PUT /_test/saat` (sunucunun saatini ayarla). Gerçek sözleşmede bunların karşılığı yoksa: sıfırlama yerine her test benzersiz TC kullanır ve stok için **fark** ölçülür; saat gerektiren testler (AC-08, AC-09, AC-10, AC-11) atlanır.

| Dosya | İçerik |
|---|---|
| `tests/kabul/surucu.py` | `Sonuc` tipi, `HttpSurucu` |
| `tests/kabul/conftest.py` | `sistem` fikstürü (sistem yoksa atla), ortak fiyatlar |
| `tests/kabul/kurulum.py` | Test verisi hazırlayan yardımcılar ("Verilen" adımları) |
| `test_uretici.py` | AC-01 … AC-03 |
| `test_teslimat.py` | AC-04 … AC-10 |
| `test_fiyat.py` | AC-11 … AC-13 |
| `test_kalite.py` | AC-14 … AC-16 |
| `test_avans.py` | AC-17 … AC-19 |
| `test_odeme.py` | AC-20 … AC-25 ve hak ediş karar tablosu (§3) |
| `test_duzeltme.py` | AC-26, AC-27 |
| `test_durum_makinesi.py` | DM-1 geçiş tablosunun 28 hücresi, DM-2 |
| `test_degismezler.py` | INV-01 … INV-11, Hypothesis ile rastgele işlem dizileri |
| `test_hyrum.py` | Sözleşmeye taşıdığımız davranışları sabitleyen testler (T-HY) |
| `test_eszamanlilik.py` | *(Hafta 10)* Eşzamanlı aynı TC kaydı (INV-10), eşzamanlı avanslar (INV-04), ödeme ile avans aynı anda (INV-05) |
| `test_sozlesme_hatalari.py` | *(Hafta 10)* `GECERSIZ_SINIF`, `GECERSIZ_TARIH`, eksik `istekKimligi`, hata önceliği 404 → 422 → 409 · *(Hafta 11)* boş alan kuralı: boş / `null` zorunlu alan → `ZORUNLU_ALAN_EKSIK` |
| `test_mutasyon_bosluklari.py` | *(Hafta 11)* Mutasyon analizinin gösterdiği boşluklar: boş ad/telefon (S-01), kayıtsız üretici (404), fiyat okuma ve aynı gün ikinci giriş, gün sınırı Türkiye saati (V-04), birden çok açık avans (S-06) — [16](16-gelistirme-gunlugu.md) §7 |
| `../../scripts/kabul_kos.py` | *(Hafta 10)* Paketi kendi portunda, kendi veritabanıyla açılan yalıtılmış bir sunucuya karşı koşar |

---

## 2. Denklik sınıfları ve sınır değerleri (H10)

Her kural için girdiler "sistemin aynı davrandığı" gruplara ayrıldı; her sınırın **altı, kendisi, üstü** sınandı.

### 2.1 TC kimlik no (S-01, AC-03)

| Sınıf | Temsilci | Beklenen |
|---|---|---|
| Geçerli: 11 rakam | 12345678901 | Kabul |
| Kısa | 1234567890 (10) | `GECERSIZ_TC` |
| Uzun | 123456789012 (12) | `GECERSIZ_TC` |
| Rakam dışı karakter | 1234567890A | `GECERSIZ_TC` |
| Boş | "" | `ZORUNLU_ALAN_EKSIK` |
| Daha önce kayıtlı | 12345678901 (ikinci kez) | `URETICI_ZATEN_KAYITLI` |

Sınırlar: 10 / **11** / 12 hane.

### 2.2 Ağırlık (S-02, AC-05)

| Sınıf | Temsilci (brüt / dara) | Beklenen |
|---|---|---|
| Geçerli, net > 0 | 520,0 / 20,0 | Kabul, net 500,0 |
| Net = 0 | 20,0 / 20,0 | `GECERSIZ_AGIRLIK` |
| Dara > brüt | 500,0 / 500,1 | `GECERSIZ_AGIRLIK` |
| Negatif | −1,0 / 0,0 | `GECERSIZ_AGIRLIK` |
| 0,1 kg'dan hassas | 500,05 / 0,0 | `GECERSIZ_AGIRLIK` |
| Dara 0 | 500,0 / 0,0 | Kabul (B-03 sorusu açık) |

Sınırlar: net **0,0** (red) / **0,1** (kabul); dara = brüt (red) / dara = brüt + 0,1 (red) / dara = brüt − 0,1 (kabul, net 0,1).

### 2.3 Günlük fiyat (S-03, AC-12, AC-13)

| Sınıf | Temsilci | Beklenen |
|---|---|---|
| Geçerli | 400,00 | Kabul |
| Sıfır | 0,00 | `GECERSIZ_FIYAT` |
| Negatif | −5,00 | `GECERSIZ_FIYAT` |
| Kuruştan hassas | 400,005 | `GECERSIZ_FIYAT` |
| Sınıf eksik | yalnız 1. ve 2. | `EKSIK_SINIF_FIYATI`, hiçbiri kaydedilmez |

Sınırlar: 0,00 / **0,01** (en küçük geçerli).

### 2.4 Avans (S-05, AC-18)

Açık avans 40.000,00 iken yeni avans:

| Sınıf | Temsilci | Beklenen açık avans |
|---|---|---|
| Sınırın altında | 0,01 | 40.000,01 |
| Tam sınır | 10.000,00 | 50.000,00 |
| Sınırın üstünde | 10.000,01 | `AVANS_SINIRI_ASILDI`, 40.000,00 kalır |
| Sıfır | 0,00 | `GECERSIZ_TUTAR` |
| Negatif | −100,00 | `GECERSIZ_TUTAR` |

### 2.5 Fiyat değişim anı (AC-09)

13:59:59 → 400,00 · **14:00:00 → ?** (test atlanır, müşteri kararı) · 14:00:01 → 420,00.

---

## 3. Karar tablosu: ödeme ve avans mahsubu (S-06, V-12)

Ödeme tutarı iki koşula bağlı: teslimatın **durumu / değeri** ve **açık avansın hak edişe göre büyüklüğü**. Hepsi teste dönüştü (H10: karar tablosu).

### 3.1 Ödeme yapılabilir mi?

| Kural | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Durum | Tartıldı | Sınıflandırıldı | Sınıflandırıldı | Reddedildi | Ödendi |
| Değer var mı? | — | Evet | Hayır | — | — |
| **Sonuç** | `GECERSIZ_DURUM` | **Ödenir** | `DEGER_HESAPLANMADI` | `GECERSIZ_DURUM` | `ZATEN_ODENDI` |
| Test | AC-24a | AC-20 | AC-24c | AC-24d | AC-23 |

### 3.2 Ne kadar ödenir?

Sabit: değer **5.000,00** (net 12,5 kg × 400,00) → kesinti %2 = **100,00** → hak ediş **4.900,00**.

| Kural | Açık avans ↔ hak ediş | Açık avans | Düşülen avans | **Ödenecek** | Kalan avans | Test |
|---|---|---|---|---|---|---|
| K1 | avans = 0 | 0,00 | 0,00 | **4.900,00** | 0,00 | KT-K1 |
| K2 | avans < hak ediş | 1.000,00 | 1.000,00 | **3.900,00** | 0,00 | KT-K2 |
| K2-sınır | hak ediş − 0,01 | 4.899,99 | 4.899,99 | **0,01** | 0,00 | KT-K2s |
| K3 | avans = hak ediş | 4.900,00 | 4.900,00 | **0,00** | 0,00 | KT-K3 |
| K4-sınır | hak ediş + 0,01 | 4.900,01 | 4.900,00 | **0,00** | 0,01 | KT-K4s |
| K4 | avans > hak ediş | 10.000,00 | 4.900,00 | **0,00** | 5.100,00 | KT-K4 = AC-21 |

Büyük tutarlı örnek: değer 200.000,00, avans 10.000,00 → ödenecek **186.000,00** (AC-20). Yuvarlama: AC-22.

> K4'ün sonucu (avans devreder) **B-19 açık**; müşteri "fazla avans sezon sonunda geri alınır" derse yalnızca sezon sonu davranışı eklenir, bu tablo değişmez.

---

## 4. Test kataloğu ve izlenebilirlik

### 4.1 Kabul kriterleri → test

| AC | Test (dosya::fonksiyon) | Tür |
|---|---|---|
| AC-01 | `test_uretici::test_ac01_yeni_uretici_kaydi` | Olumlu |
| AC-02 | `test_uretici::test_ac02_ayni_tc_ikinci_kayit_reddedilir` | Olumsuz + durum değişmez |
| AC-03 | `test_uretici::test_ac03_tc_bicimi` (5 satır) | Sınır |
| AC-04 | `test_teslimat::test_ac04_net_agirlik` | Olumlu |
| AC-05 | `test_teslimat::test_ac05_agirlik_sinirlari` (6 satır) | Sınır |
| AC-06 | `test_teslimat::test_ac06_kayitsiz_uretici` | Olumsuz |
| AC-07 | `test_teslimat::test_ac07_ayni_gun_iki_teslimat` | Olumlu (B-01 açık) |
| AC-08 | `test_teslimat::test_ac08_fiyat_tartimda_dondurulur` | Olumlu, saat kancası |
| AC-09 | `test_teslimat::test_ac09_fiyat_degisim_ani` (3 satır, 1'i "?") | Sınır, saat kancası |
| AC-10 | `test_teslimat::test_ac10_fiyatsiz_gunde_tartim` | Olumlu |
| AC-11 | `test_fiyat::test_ac11_fiyat_girilince_fiyatsiz_teslimat_fiyat_alir` | Olumlu |
| AC-12 | `test_fiyat::test_ac12_fiyat_sinirlari` (4 satır) | Sınır |
| AC-13 | `test_fiyat::test_ac13_eksik_sinif_fiyati` | Olumsuz + durum değişmez |
| AC-14 | `test_kalite::test_ac14_siniflandirma_deger_ve_stok` | Olumlu |
| AC-15 | `test_kalite::test_ac15_ret_degersiz_stoka_girmez` | Olumlu |
| AC-16 | `test_kalite::test_ac16_yeniden_siniflandirma_reddedilir` | Olumsuz |
| AC-17 | `test_avans::test_ac17_avans_acik_avansi_artirir` | Olumlu |
| AC-18 | `test_avans::test_ac18_avans_siniri` (5 satır) | Sınır |
| AC-19 | `test_avans::test_ac19_ayni_istek_iki_kez_islenmez` | Mükerrer |
| AC-20 | `test_odeme::test_ac20_odeme_dokumu_ve_mahsup` | Olumlu + dokunulmayanlar |
| AC-21 | `test_odeme::test_karar_tablosu` (K4) | Karar tablosu |
| AC-22, AC-22b | `test_odeme::test_ac22_kurus_yuvarlamasi` (2 satır) | Sınır |
| AC-23 | `test_odeme::test_ac23_odenmis_teslimat_tekrar_odenemez` | Olumsuz |
| AC-24 | `test_odeme::test_ac24_odemeye_hazir_olmayan` (4 satır) | Durum tablosu |
| AC-25 | `test_odeme::test_ac25_eszamanli_odeme` (20 tekrar) | Eşzamanlı |
| AC-26 | `test_duzeltme::test_ac26_duzeltme_ve_iz` | Olumlu |
| AC-27 | `test_duzeltme::test_ac27_odenmis_duzeltilemez` | Olumsuz |

**28 / 28 kabul kriteri (AC-22b dahil) teste bağlı.**

### 4.2 Durum makinesi → test

`test_durum_makinesi.py` DM-1 tablosunun **her hücresini** (4 durum × 7 olay = 28) parametreli olarak sınar:
- **7 geçiş hücresi** (5'i koşullu, koşulun iki kolu da) → beklenen yeni durum;
- **14 "—" hücresi** → hata ve **durum değişmez**;
- **7 "?" hücresi** → `pytest.skip("müşteri kararı: B-xx")`.

"iptal et" ve "itiraz et" olayları için sözleşmede işlem olmadığından bu olayların "—" hücreleri de atlanır; "?" kararları gelince işlemler sözleşmeye eklenecek.

DM-2 Avans: T-DM2-01 … 05, karar tablosu K1–K4 ile aynı veriler.

### 4.3 Değişmezler → test (`test_degismezler.py`)

Hypothesis rastgele bir **işlem dizisi** üretir (üretici kaydet, tart, sınıf ver, fiyat gir, avans ver, öde, düzelt — geçerli ve geçersiz girdilerle), diziyi sisteme uygular ve her diziden sonra değişmezleri **yalnızca sorgularla** denetler:

| INV | Nasıl gözlenir? | Kâhin |
|---|---|---|
| INV-01 | Ödeme dökümlerinin toplamı (ödenecek + düşülen) ≤ ödenmiş teslimat değerleri toplamı | Sorgu sonuçları |
| INV-02 | Her teslimatın ödeme listesi uzunluğu ≤ 1 | Sorgu |
| INV-03 | Her ödeme dökümünde ödenecek ≥ 0,00 | Sorgu |
| INV-04 | Her üreticinin açık avansı 0,00 … 50.000,00 | Sorgu |
| INV-05 | Testin kendi tuttuğu "kabul edilen avanslar toplamı" = açık avans + düşülen avanslar toplamı | Testin kaydı |
| INV-06 | Her teslimatın net ağırlığı > 0,0 | Sorgu |
| INV-07 | Her sınıfın stoku = o sınıftaki Sınıflandırıldı/Ödendi teslimatların net toplamı (satış yokken; V-20 ile satılan kg düşülür) | Teslimatlardan **bağımsız hesap** (ADR-007, seçenek 3) |
| INV-08 | Ödendi olan teslimatın alanları sonraki işlemlerden sonra aynı | Önce/sonra karşılaştırma |
| INV-09 | Fiyatı bağlanmış teslimatın birim fiyatı sonraki fiyat girişlerinden sonra aynı | Önce/sonra karşılaştırma |
| INV-10 | Aynı TC ile ikinci kayıt her zaman reddedilir | Testin kaydı |
| INV-11 | Değer = net × birim fiyat (yarım yukarı kuruşa) | Testte `Decimal` ile **bağımsız hesap** |

Hafta 11'de bu testler gerçek veritabanıyla ve eşzamanlı işlemlerle güçlendirilecek.

### 4.3b Eşzamanlılık testleri (`test_eszamanlilik.py`, Hafta 10)

| Test | Kurulum | Beklenen | Değişmez |
|---|---|---|---|
| Aynı TC ile 8 eşzamanlı kayıt (5 tekrar) | — | Tam 1 kabul, 7 × `URETICI_ZATEN_KAYITLI`; kayıtlı üretici kabul edilen istekteki | INV-10 |
| 0,00 açık avansa 8 eşzamanlı 10.000,00 avans (5 tekrar) | — | Tam 5 kabul, 3 × `AVANS_SINIRI_ASILDI`, açık avans 50.000,00 | INV-04 |
| Ödeme ile 5.000,00 avans aynı anda (3 tekrar) | Açık avans 10.000,00, değer 200.000,00 | Açık + düşülen = 15.000,00; iki sıradan biri: (5.000 / 10.000) ya da (0 / 15.000) | INV-05 |

### 4.4 Hyrum sabitleme testleri (`test_hyrum.py`)

| No | Sabitlenen davranış |
|---|---|
| T-HY-01 | Üreticinin teslimat listesi tartım zamanına göre artan sırada |
| T-HY-02 | Para alanları 2 basamaklı, ağırlık alanları 1 basamaklı **metin** |
| T-HY-03 | Fiyatı olmayan teslimatta `birimFiyatlar` ve `deger` alanı **var ve `null`** |
| T-HY-04 | Aynı `istekKimligi` ile tekrarlanan ödeme ilk cevabın aynısını döner |

---

## 5. Hangi test hangi hatayı yakalar? (mutasyon tahmini)

Hafta 11'de mutmut ile ölçülecek. Şimdilik her kural için agent'ın yapabileceği **makul bir hata** (mutant) ve onu öldüren test elle eşlendi. Bir mutantı hiçbir test öldürmüyorsa paket eksik demektir.

| Kural | Mutant (yanlış sürüm) | Öldüren test |
|---|---|---|
| net > 0 (V-05) | `>` yerine `>=` | AC-05 satır 20,0/20,0 |
| Ağırlık hassasiyeti 0,1 kg | Hassasiyet denetimi yok | AC-05 satır 500,05 |
| TC 11 hane | `len == 11` yerine `len >= 11` | AC-03 satır 12 hane |
| TC benzersiz (INV-10) | Kontrol yok, ikinci kayıt üzerine yazar | AC-02 ("hâlâ Ahmet Yılmaz") |
| Fiyat > 0 | `>` yerine `>=` | AC-12 satır 0,00 |
| Fiyat tam takım | Eksik sınıfla kısmi kayıt | AC-13 ("hiçbir fiyat kaydedilmez") |
| Fiyat tartımda dondurulur (V-01) | Sınıflandırma anındaki fiyat kullanılır | AC-08 (420 ≠ 400) |
| Fiyat bir kez bağlanır (INV-09) | Yeni fiyat girişi eski teslimatın fiyatını ezer | T-DM1-10, T-DM1-14 |
| Stok sınıflandırmayla artar (V-17) | Stok tartımda artar | DM-1 "tart → stok değişmez" testi, AC-14 |
| Ret stoka girmez (V-07) | Ret de stoka eklenir | AC-15 |
| Yeniden sınıflandırma yok | Durum denetimi yok | AC-16, T-DM1-12/13 |
| Kesinti %2 (V-10) | Oran 0,2 ya da kesinti hiç yok | AC-20 (4.000,00) |
| Kesinti avanstan **önce** (V-12) | `(değer − avans) × %2` | AC-20 (3.800 ≠ 4.000) |
| Avans **hak edişten** düşülür | Avans değerden düşülür | Karar tablosu K4 (kalan 5.000 ≠ 5.100) |
| `min(avans, hak ediş)` | `min` yok, ödenecek eksiye düşer | K4 (ödenecek −5.100 ≠ 0), INV-03 |
| `min` yerine `<` / `<=` karışıklığı | Eşitlikte yanlış kol | K3, K2-sınır, K4-sınır |
| Yarım yukarı yuvarlama (V-09) | `ROUND_HALF_EVEN` (bankacı) | AC-22 (3.030,505 → 3.030,50 ≠ 3.030,51), AC-22b |
| `float` yasak | `float` ile çarpma | **AC-22b** (10,1 × 300,45 `float`'ta 3.034,5449999… → 3.034,54 ≠ 3.034,55). Dikkat: AC-22 bu mutantı **öldürmüyor** — `float` orada tesadüfen doğru sonuç veriyor; AC-22b bu yüzden eklendi |
| Avans sınırı ≤ 50.000 | `<=` yerine `<` | AC-18 satır 10.000,00 |
| Avans > 0 | Sıfır avans kabul | AC-18 satır 0,00 |
| Mükerrer istek | İstek kimliği yok sayılır | AC-19, T-HY-04 |
| Tek ödeme (INV-02) | `ZATEN_ODENDI` denetimi yok | AC-23 |
| Bölünmez ödeme (ADR-004) | Benzersizlik kısıtı / işlem yok | AC-25 (20 tekrarda en az birinde 2 ödeme) |
| Dokunulmayanlar | Mahsup yanlış üreticiden yapılır | AC-20 ("diğer üretici 7.000,00 kalır") |
| Durum geçişi Ödendi | Ödeme sonrası durum değişmez | AC-20 (durum ODENDI) |
| Düzeltme stoku günceller | Stok eski net ile kalır | AC-26 (1.950,0) |
| Ödenmiş düzeltilemez (V-15) | Durum denetimi yok | AC-27, T-DM1-20 |
| Düzeltme gerekçesi zorunlu | Gerekçesiz kabul | T-DM1-11 |

**Bilinçli olarak öldürülemeyen mutantlar:** AC-09'daki 14:00:00 sınırı (`<` mı `<=` mi) müşteri kararı gelene kadar test edilmiyor. B-37 (yuvarlama kalemde mi, toplamda mı) farklı yorumlanırsa AC-22 değişir.

---

## 6. Bilinen sınırlar ve riskler

| Risk | Etki | Önlem |
|---|---|---|
| Gerçek arayüz sözleşmesi taslaktan farklı | Testler çalışmaz | Yalnızca `HttpSurucu` değişir; beklenen değerler aynı kalır |
| Sözleşmede saat kancası yok | AC-08 … AC-11 atlanır | Hocaya sorulacak (12 §4 madde 1) |
| Sözleşmede sıfırlama kancası yok | Testler birbirini etkiler | Benzersiz TC'ler ve stokta fark ölçümü |
| Eşzamanlılık testi kararsız (bazen geçer) | AC-25 ve §4.3b hatayı her koşuda yakalamayabilir | Tekrarlı testler; yazma kilidi kaldırılınca 5 tekrardan birinde yakalandı ([16](16-gelistirme-gunlugu.md) §6) |
| Paylaşılan sunucuda iki koşu birbirinin verisini siler | Sahte başarısızlık (B-G7) | `scripts/kabul_kos.py` her koşuya ayrı sunucu açar |
| Müşteri kararları (B-01, B-02, B-17, B-19, B-20, B-21, B-37) | Beklenen değerler değişebilir | Her testte dayanak V-xx/B-xx yazılı; karar gelince ilgili satır güncellenir ve değişiklik geçmişine işlenir |
