# Kullanım Senaryoları

**Şablon (H5-S11/S12; Jacobson 1992, yazım biçimi Cockburn 2000):** Birincil aktör · Ön koşul · Ana akış (numaralı) · Son koşul · Alternatif akışlar.
Alternatifler Cockburn numaralandırmasıyla yazılır: **3a** = ana akışın 3. adımındaki ilk alternatif.

> Hocanın uyarısı (H5-S12 NOT): Agent'lar alternatif akışları atlar; **eşzamanlılık demoda hiç görülmez.** Her senaryoda eşzamanlılık, dış sistemin cevap vermemesi, mükerrer kayıt ve zaman sınırı alternatiflerini aradık.

Değerler çalışma varsayımlarına dayanır: [00-calisma-varsayimlari.md](00-calisma-varsayimlari.md).

## Senaryo listesi

| No | Senaryo | Birincil aktör | Öncelik (MoSCoW, taslak) |
|---|---|---|---|
| UC-01 | Üretici kaydet | Kantar görevlisi | Must |
| UC-02 | Teslimatı tart | Kantar görevlisi | Must |
| UC-03 | Günlük fiyatları gir | Yönetici | Must |
| UC-04 | Kalite sınıfı ver | Kalite uzmanı | Must |
| UC-05 | Avans ver | Muhasebe | Must |
| UC-06 | Teslimatı öde | Muhasebe | Must |
| UC-07 | Tartımı düzelt | Kantar görevlisi | Should |
| UC-08 | Rapor al | Yönetici | Should |
| UC-09 | Depodan ürün sat | Muhasebe | Should |
| UC-10 | Alıcı kaydet | Muhasebe | Should |

> MoSCoW önceliğini müşteri verir (H4-S14); bu sütun bizim önerimizdir.

---

## UC-01 Üretici kaydet

- **Birincil aktör:** Kantar görevlisi
- **Ön koşul:** Görevli sisteme girmiş.
- **Ana akış:**
  1. Görevli üreticinin TC kimlik no, ad-soyad ve telefonunu girer.
  2. Sistem bilgileri doğrular.
  3. Sistem üreticiyi kaydeder ve bir üretici no verir.
- **Son koşul:** Üretici sorgulanabilir ve teslimat açılabilir.
- **Alternatif akışlar:**
  - **2a.** TC kimlik no ile kayıtlı bir üretici zaten var: Sistem kaydı reddeder, mevcut üreticiyi gösterir. (V-16)
  - **2b.** Zorunlu bir alan boş ya da TC kimlik no geçersiz biçimde: Sistem hangi alanın hatalı olduğunu söyler, kayıt yapılmaz.
  - **3a.** İki görevli aynı TC kimlik no ile aynı anda kayıt açar: Yalnızca biri kaydedilir; diğeri 2a'daki gibi reddedilir. *(eşzamanlılık)*

## UC-02 Teslimatı tart

- **Birincil aktör:** Kantar görevlisi
- **Ön koşul:** Üretici kayıtlı.
- **Ana akış:**
  1. Görevli üreticiyi seçer ve yeni teslimat açar.
  2. Görevli brüt ağırlığı girer.
  3. Görevli dara ağırlığını girer.
  4. Sistem net ağırlığı (brüt − dara) hesaplar ve gösterir.
  5. Sistem tartım anındaki günlük fiyatları teslimata bağlar. (V-01)
  6. Sistem teslimatı "Tartıldı" durumunda kaydeder ve teslimat no ile makbuz verir.
- **Son koşul:** Teslimat "Tartıldı" durumunda, net ağırlığı ve tartım zamanı bellidir; kalite sınıflandırmasını bekler.
- **Alternatif akışlar:**
  - **1a.** Üretici kayıtlı değil: Sistem teslimat açmaz, önce kayıt ister. (V-16)
  - **1b.** Aynı üretici aynı gün daha önce teslimat yapmış: Sistem yeni bir teslimat olarak açar. (V-06; B-01 AÇIK)
  - **4a.** Dara ≥ brüt ya da ağırlık negatif / sıfır: Sistem hata verir, teslimat kaydedilmez. (V-05)
  - **5a.** O gün için fiyat henüz girilmemiş: Teslimat "Tartıldı" olarak kaydedilir ama fiyatı boş kalır; fiyat girilince bağlanır. (V-03; B-15 AÇIK)
  - **2a.** Kantar cihazından ağırlık okunamıyor: *(B-06 AÇIK: elle giriş mi, bekleme mi?)*
  - **6a.** Bağlantı / sunucu kesilir: *(B-36 AÇIK: çevrimdışı devam mı?)*

## UC-03 Günlük fiyatları gir

- **Birincil aktör:** Yönetici
- **Ön koşul:** Yönetici sisteme girmiş.
- **Ana akış:**
  1. Yönetici tarihi seçer (varsayılan: bugün).
  2. Yönetici her kalite sınıfı için TL/kg fiyatını girer. (V-02)
  3. Sistem fiyatları geçerlilik zamanıyla kaydeder.
  4. Sistem o gün fiyatsız tartılmış teslimatlara bu fiyatları bağlar. (V-03)
- **Son koşul:** O andan sonraki tartımlar bu fiyatları alır; daha önce fiyatı dondurulmuş teslimatlar **değişmez**. (V-01)
- **Alternatif akışlar:**
  - **2a.** Fiyat ≤ 0 ya da bir sınıf eksik: Sistem kaydetmez, eksik/hatalı sınıfı söyler.
  - **3a.** O gün için zaten fiyat var (gün içi değişiklik): Yeni fiyat bu andan sonraki tartımlar için geçerli olur; önceki teslimatlar eski fiyatta kalır. (V-01; B-12 AÇIK)
  - **3b.** Geçmiş bir tarih için fiyat girilmeye çalışılıyor: *(AÇIK: izin var mı?)*

## UC-04 Kalite sınıfı ver

- **Birincil aktör:** Kalite uzmanı
- **Ön koşul:** Teslimat "Tartıldı" durumunda.
- **Ana akış:**
  1. Uzman sınıflandırma bekleyen teslimatlardan birini seçer.
  2. Uzman kalite sınıfını seçer: 1., 2., 3. sınıf ya da Ret. (V-07)
  3. Sistem teslimat değerini hesaplar: net kg × sınıfın dondurulmuş birim fiyatı. (V-09)
  4. Sistem teslimatı "Sınıflandırıldı" durumuna geçirir ve net kg'ı ilgili sınıfın stokuna ekler. (V-17)
- **Son koşul:** Teslimat değeri belli; ödemeye hazır.
- **Alternatif akışlar:**
  - **2a.** Sınıf "Ret": Teslimat "Reddedildi" durumuna geçer; değeri 0, stoka girmez. (V-07; B-07 AÇIK: ürün üreticiye iade mi?)
  - **3a.** Teslimata henüz fiyat bağlanmamış (5a, UC-02): Sistem sınıfı kaydeder ama değeri hesaplamaz; fiyat girilince hesaplar.
  - **1a.** Teslimat zaten sınıflandırılmış: Sistem yeniden sınıflandırmaya izin vermez. *(B-11 AÇIK: itiraz süreci?)*
  - **4a.** İki uzman aynı teslimatı aynı anda sınıflandırır: Yalnızca ilki kabul edilir. *(eşzamanlılık)*

## UC-05 Avans ver

- **Birincil aktör:** Muhasebe
- **Ön koşul:** Üretici kayıtlı.
- **Ana akış:**
  1. Muhasebe üreticiyi seçer ve avans tutarını girer.
  2. Sistem üreticinin açık avans toplamını kontrol eder.
  3. Sistem avansı kaydeder ve üreticinin açık avans toplamını günceller.
- **Son koşul:** Avans, üreticinin sonraki ödemelerinden düşülmeyi bekler. (V-12)
- **Alternatif akışlar:**
  - **2a.** Yeni avansla açık avans toplamı 50.000 TL'yi aşıyor: Sistem reddeder, verilebilecek en yüksek tutarı söyler. (V-11; B-17 AÇIK)
  - **1a.** Tutar ≤ 0: Sistem reddeder.
  - **3a.** Aynı avans iki kez gönderilir (çift tıklama / ağ tekrarı): Avans yalnızca bir kez kaydedilir. *(mükerrer kayıt)*

## UC-06 Teslimatı öde

- **Birincil aktör:** Muhasebe
- **Ön koşul:** Teslimat "Sınıflandırıldı" durumunda, değeri hesaplanmış.
- **Ana akış:**
  1. Muhasebe ödenecek teslimatı seçer.
  2. Sistem ödeme dökümünü hesaplar ve gösterir: teslimat değeri, kesinti (%2), hak ediş, düşülen avans, ödenecek tutar. (V-10, V-12)
  3. Muhasebe ödemeyi onaylar.
  4. Sistem ödemeyi kaydeder, açık avansı düşer, teslimatı "Ödendi" durumuna geçirir.
  5. Sistem üretici için ödeme dökümü verir.
- **Son koşul:** Teslimat "Ödendi"; üreticinin açık avansı mahsup edilen kadar azaldı.
- **Alternatif akışlar:**
  - **1a.** Teslimat "Reddedildi", "Tartıldı" ya da zaten "Ödendi": Sistem ödemeye izin vermez, nedenini söyler.
  - **2a.** Açık avans hak edişten büyük: Ödenecek tutar 0 olur; kalan avans açık kalır. (V-12; B-19 AÇIK)
  - **3a.** Aynı teslimat için iki ödeme isteği aynı anda gelir: Yalnızca biri işlenir; diğeri "zaten ödendi" ile reddedilir. *(eşzamanlılık — çift ödeme)*
  - **4a.** Banka ödemeyi gerçekleştiremedi: *(B-23 AÇIK; V-13'e göre ödeme sistem dışında yapıldığı için kapsam dışı)*

## UC-07 Tartımı düzelt

- **Birincil aktör:** Kantar görevlisi
- **Ön koşul:** Teslimat "Tartıldı" ya da "Sınıflandırıldı" durumunda (ödenmemiş).
- **Ana akış:**
  1. Görevli teslimatı seçer, doğru brüt ve dara değerlerini girer ve bir gerekçe yazar.
  2. Sistem net ağırlığı ve (sınıflandırılmışsa) teslimat değerini ve stoku yeniden hesaplar.
  3. Sistem eski değerleri, yeni değerleri, gerekçeyi, kimin ve ne zaman düzelttiğini kaydeder.
- **Son koşul:** Teslimat yeni ağırlıkla geçerli; eski değer iz kaydında görülebilir.
- **Alternatif akışlar:**
  - **1a.** Teslimat "Ödendi": Düzeltme reddedilir. (V-15; B-26 AÇIK: düzeltme kaydıyla mı yapılmalı?)
  - **1b.** Gerekçe boş: Sistem kaydetmez.

## UC-09 Depodan ürün sat

- **Birincil aktör:** Muhasebe (ya da yönetici)
- **Ön koşul:** Satılacak sınıftan depoda ürün var.
- **Ana akış:**
  1. Muhasebe kayıtlı alıcıyı ve kalite sınıfını seçer, kg'ı ve TL/kg fiyatını girer.
  2. Sistem stokun yettiğini denetler ve tutarı hesaplar (kg × fiyat).
  3. Sistem satışı kaydeder ve kg'ı o sınıfın stokundan düşer (ikisi birden ya da hiçbiri).
- **Son koşul:** Satış listede görünür; stok satılan kg kadar azalmıştır. (V-20)
- **Alternatif akışlar:**
  - **1a.** Alıcı kayıtlı değil: Muhasebe aynı pencerede yeni alıcı ekler (UC-10), sonra satışa devam eder.
  - **2a.** Stok yetmiyor: Sistem satışı kaydetmez, depodaki miktarı söyler (`STOK_YETERSIZ`).
  - **2b.** Aynı ürün için iki satış aynı anda gelir: Stok ikisine yetmiyorsa yalnızca biri işlenir. *(eşzamanlılık)*
  - **3a.** Aynı istek ikinci kez gelir (çift tıklama, bağlantı kopması): Yeni satış oluşmaz, ilk satış gösterilir.

## UC-10 Alıcı kaydet

- **Birincil aktör:** Muhasebe (ya da yönetici)
- **Ana akış:** Muhasebe alıcının adını ve isterse telefonunu girer; sistem alıcıya numara verir. Alıcı bundan sonra satışta listeden seçilir.
- **Son koşul:** Alıcı, toplam alışıyla birlikte Alıcılar listesinde görünür.
- **Alternatif akışlar:**
  - **1a.** Ad boş: Sistem kaydetmez (`ZORUNLU_ALAN_EKSIK`).
  - **1b.** Aynı adla alıcı var: Sistem kaydetmez (`ALICI_ZATEN_KAYITLI`).

## UC-08 Rapor al

- **Birincil aktör:** Yönetici
- **Ana akış:** Yönetici rapor türünü ve tarih aralığını seçer; sistem raporu gösterir.
- **Aday raporlar** (B-33 AÇIK): günlük alım (teslimat sayısı, kg, tutar), kalite sınıfı bazında stok, üretici hesap dökümü (teslimatlar, avanslar, ödemeler, kalan borç).
- **Kural:** Rapor tabloları kendisi okumaz, ilgili modüllere sorar ve kuralları yeniden uygulamaz (H7-S10/S12).
