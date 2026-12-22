# Modül Listesi

**Ölçüt (Parnas 1972, H7-S9):** (a) İleride değişebilecek kararları belirle, (b) her birini bir modüle sakla. Her modül, diğerlerinden **sakladığı bir tasarım kararıyla** tanımlanır.

> "'Bu modül hangi kararı gizliyor?' sorusunun tek cümlelik cevabı, agent'a verilebilecek en iyi bağlamdır." (H7-S9)
> Ara teslim kontrol listesi (H9-S26): "Her modülün gizlediği karar tek cümleyle yazılı mı?"

**Diğer kurallar:**
- **Modül (H7-S7):** Dışarıya belirli bir arayüz sunan, içi bu arayüzün arkasında kalan ve tek başına değiştirilebilen parça.
- **Arayüzü ben belirlerim, içini agent yazar.** Agent'ın arayüzü değiştirmesine izin verilmez (H7-S8).
- **Derin modül (Ousterhout, H7-S19/S20):** Az ve güçlü işlem; kontroller ve sıralama içeride.
- **Düşük bağlaşım, yüksek uyum (H7-S12/S13):** Bir modül başka bir modülün verisini doğrudan okumaz, arayüzüne sorar. `yardimci`, `ortak`, `utils` adlı modül **açılmaz**.
- **Bağlam penceresine sığmak (H7-S23):** Bir modülü değiştirmek için o modülün kendisi, arayüzü ve testleri yetmeli.

---

## 1. Modüller ve gizledikleri kararlar

### Merkez (iş kuralları)

| No | Modül | Gizlediği karar (tek cümle) | Değişirse neden? | Belirsizlik |
|---|---|---|---|---|
| M-01 | **Üretici Kaydı** | Bir üreticiyi tanımlamak için hangi bilgilerin zorunlu olduğu ve kimliğin nasıl doğrulandığı. | Kooperatif ortaklığı, IBAN, vekil eklenmesi | B-25, B-27, B-29 |
| M-02 | **Teslimat** | Bir teslimatın yaşam döngüsü: hangi durumda hangi işleme izin verildiği (DM-1). | İptal, itiraz, yeni durum eklenmesi | B-07, B-38, B-39 |
| M-03 | **Fiyat Defteri** | Fiyatın nasıl saklandığı ve belirli bir an için hangi fiyatın geçerli olduğu. | "Ödeme anının fiyatı geçerli" kararı, borsadan fiyat alınması | B-02, B-12 … B-15 |
| M-04 | **Kalite Kuralları** | Hangi kalite sınıflarının olduğu ve (ileride) ölçümlerden sınıfa nasıl gidildiği. | Sınıf sayısı, nem/randıman ölçütleri | B-08 … B-10 |
| M-05 | **Hak Ediş Kuralları** | Teslimat değerinden ödenecek tutara giden formül: kesintiler, sıraları ve yuvarlamanın hangi kalemde yapıldığı. | Yeni kesinti türü, oran değişikliği, sıra değişikliği | B-09, B-20, B-21, B-37 |
| M-06 | **Avans Hesabı** | Avansın sınırı, nasıl tutulduğu ve ödemelerden hangi kurala göre düşüldüğü. | Avans sınırının teslimat değerine ya da kalite sınıfına bağlanması | B-17 … B-19 |
| M-07 | **Ödeme** | Bir ödemenin bölünmez (ya hep ya hiç) biçimde nasıl gerçekleştirildiği ve çift ödemenin nasıl engellendiği. | Kısmi ödeme, toplu ödeme, banka entegrasyonu | B-22 … B-26 |
| M-08 | **Stok** | Stokun hangi kırılımda tutulduğu (şimdilik kalite sınıfı bazında kg). | Parti bazında stok, fire ve çıkışlar | B-30 … B-32 |
| M-09 | **Raporlama** | Raporların içeriği ve biçimi. Kendisi kural uygulamaz, diğer modüllere sorar. | Yeni rapor istekleri | B-33 |
| M-10 | **Yetki** | Hangi rolün hangi işlemi yapabildiği. | Yeni rol, üreticinin sisteme girmesi | B-34 |
| M-11 | **Takvim** | "Gün"ün ne zaman başlayıp bittiği ve hangi saat diliminin kullanıldığı. | İş günü tanımı, hasat günü | B-16 |
| M-12 | **Para ve Ağırlık** (değer tipleri) | Tutarların ve ağırlıkların hassasiyeti ve yuvarlama yöntemi (kuruş, yarım yukarı; 0,1 kg). | Tam TL'ye yuvarlama, gram hassasiyeti | B-04, B-37 |
| M-13 | **Satış** | Depodan çıkışın nasıl kaydedildiği: bir satışta neyin tutulduğu ve tekrar gelen isteğin nasıl tanındığı. | İade, tahsilat eklenmesi | B-31, B-46 |
| M-14 | **Alıcı Kaydı** | Bir alıcıyı tanımlamak için hangi bilgilerin gerektiği ve iki kaydın aynı alıcı sayılıp sayılmadığı. | Vergi no, adres, cari hesap eklenmesi | B-46 |

> M-12 bir "yardımcı" modül değildir: tek bir kararı (hassasiyet ve yuvarlama yöntemi) gizler. Yuvarlamanın **hangi kalemde** yapıldığı ise M-05'in kararıdır.

### Kenar (dış dünyayla konuşan bağdaştırıcılar — Hafta 8'de hexagonal mimariyle ayrıntılanacak)

| No | Bağdaştırıcı | Gizlediği karar | Test için sahte sürümü | Belirsizlik |
|---|---|---|---|---|
| K-01 | **API** (arayüz sözleşmesi) | Dış dünyaya verilen sözün biçimi: adresler, alan adları, hata kodları. | — (gizli testler buradan girer) | Sözleşme belgesi yok |
| K-02 | **Kantar** | Kantar cihazının veri biçimi ve bağlantı yöntemi (otomatik ya da elle giriş). | Sabit ağırlık döndüren kantar | B-06 |
| K-03 | **Banka** | Ödemenin nasıl gönderildiği. | Her zaman "onay" / her zaman "ret" diyen banka | B-23 |
| K-04 | **Kalıcılık** | Verinin hangi veritabanında, nasıl tutulduğu. | Bellek içi depo | — |
| K-05 | **Saat** | Şu anki zamanın nereden alındığı. | Testte zamanı elle ayarlanabilen saat (ör. "14:00:00") | AC-09 |

> K-05 sayesinde "fiyat tam 14:00:00'da değişti" gibi sınır testleri gerçek saati beklemeden yazılabilir.

---

## 2. Arayüzler (derin)

Her modülün dışarı açtığı **az sayıda** işlem. Sözleşmeleri [09-sozlesmeler-degismezler.md](09-sozlesmeler-degismezler.md) dosyasındadır.

| Modül | Dışarı açılan işlemler | Sözleşme |
|---|---|---|
| M-01 Üretici Kaydı | `kaydet(tc, ad, telefon) → ÜreticiNo \| Hata` · `bul(tc veya no) → Üretici \| Yok` | S-01 |
| M-02 Teslimat | `tart(üretici, brüt, dara) → TeslimatNo \| Hata` · `sınıfVer(no, sınıf \| RET) → Tamam \| Hata` · `tartımıDüzelt(no, brüt, dara, gerekçe) → Tamam \| Hata` · `sorgula(no) → Teslimat` · `ödendiİşaretle(no, ödemeNo)` *(yalnızca M-07 çağırır, ödeme işleminin içinde)* | S-02, S-04, S-07 |
| M-03 Fiyat Defteri | `fiyatlarıGir(tarih, sınıf fiyatları) → Tamam \| Hata` · `geçerliFiyat(an, sınıf) → Fiyat \| Yok` | S-03 |
| M-04 Kalite Kuralları | `sınıflar() → Sınıf listesi` | — |
| M-05 Hak Ediş Kuralları | `teslimatDeğeri(net, birimFiyat) → Para` · `hakEdiş(değer) → (kesinti, hakEdiş)` | S-06'nın hesap kısmı |
| M-06 Avans Hesabı | `avansVer(üretici, tutar, istekKimliği) → Tamam \| Hata` · `açıkAvans(üretici) → Para` · `mahsupEt(üretici, enFazla) → düşülen` *(yalnızca M-07 çağırır)* | S-05 |
| M-07 Ödeme | `ödemeYap(teslimatNo, istekKimliği) → Ödendi(döküm) \| Reddedildi(gerekçe)` | S-06 |
| M-08 Stok | `ekle(sınıf, kg)` · `çıkar(sınıf, kg)` *(yalnızca M-02 ve M-13 çağırır; stok yetmezse Hata)* · `stok(sınıf) → Kg` | — |
| M-09 Raporlama | `günlükAlım(tarih)` · `stokRaporu()` · `üreticiDökümü(üretici, aralık)` | — |
| M-14 Alıcı Kaydı | `kaydet(ad, telefon) → AlıcıNo \| Hata` · `bul(no) → Alıcı \| Yok` | S-09 |
| M-13 Satış | `satışYap(alıcıNo, sınıf, kg, birimFiyat, istekKimliği) → Satış \| Hata` · `satışlar() → Satış listesi` | S-08 |
| M-10 Yetki | `izinVarMı(kullanıcı, işlem) → Evet \| Hayır` | — |
| M-11 Takvim | `günü(an) → Tarih` · `aynıGün(an1, an2) → Evet \| Hayır` | — |

### Derin ve sığ arayüz: ödeme örneği (H7-S19/S20)

**Sığ (yapmayacağız):** Ödeme adımları dışarı açılır; sırayı her çağıran kendisi kurar.

```text
kilitAl(teslimat) → durumKontrol(teslimat) → değerHesapla(teslimat) → kesintiHesapla(değer)
→ avansMahsupEt(üretici, hakEdiş) → ödemeKaydet(...) → durumuÖdendiYap(teslimat) → kilitBırak(teslimat)
```

Çağıran bir adımı atlar ya da sırayı karıştırırsa çift ödeme (INV-02) veya avans kaybı (INV-05) oluşur. Hata, sırayı kuran **her yerde** doğabilir.

**Derin (yapacağız):**

```text
ödemeYap(teslimatNo, istekKimliği) → Ödendi(döküm) | Reddedildi(gerekçe)
```

Kilit, durum kontrolü, hesap, avans mahsubu ve kayıt **içeride, tek yerde** ve bölünmez yapılır. Hatanın olabileceği yer teke iner; o tek yer sözleşme (S-06) ve testlerle (AC-20 … AC-25) korunur.

> Hocanın notu (H7-S20): "Agent'lar … sırayı çoğu zaman doğru kurar; ama 'çoğu zaman' yetmez."

---

## 3. Bağımlılıklar

```mermaid
flowchart TD
    API["K-01 API"] --> YET["M-10 Yetki"]
    API --> URT["M-01 Üretici Kaydı"]
    API --> TES["M-02 Teslimat"]
    API --> FYT["M-03 Fiyat Defteri"]
    API --> AVN["M-06 Avans Hesabı"]
    API --> ODM["M-07 Ödeme"]
    API --> RAP["M-09 Raporlama"]
    PNL["Yönetim paneli"] --> SAT["M-13 Satış"]

    TES --> URT
    TES --> FYT
    TES --> KAL["M-04 Kalite Kuralları"]
    TES --> HAK["M-05 Hak Ediş Kuralları"]
    TES --> STK["M-08 Stok"]
    TES --> TKV["M-11 Takvim"]

    ODM --> TES
    ODM --> HAK
    ODM --> AVN

    AVN --> URT
    FYT --> TKV

    RAP --> TES
    RAP --> AVN
    RAP --> STK
    RAP --> SAT
    SAT --> STK
    SAT --> ALC["M-14 Alıcı Kaydı"]
    RAP --> ALC
    SAT --> KAL
    RAP --> URT
```

- **Döngü yok:** Hiçbir modül, kendisine bağımlı olan bir modüle bağımlı değildir.
- **Raporlama yalnızca sorar:** Tabloları doğrudan okumaz, kuralları yeniden uygulamaz (H7-S10/S12).
- **Stoku yalnızca Teslimat (giriş, düzeltme) ve Satış (çıkış) değiştirir:** "Eksiye düşemez" kuralı (INV-12) Stok'un kendisindedir ([ADR-009](adr/ADR-009-satis-ve-stok-cikisi.md)). Alternatif: Stok, "teslimat sınıflandırıldı" olayını dinler (gözlemci kalıbı, H8 olay güdümlü). Karar: doğrudan çağrı, aynı işlem içinde ([ADR-007](adr/ADR-007-stok-guncellemesi.md)).
- **Avans mahsubunu yalnızca Ödeme çağırır:** INV-05 (avans korunumu) tek yerde korunur.
- M-12 (Para ve Ağırlık) bütün merkez modüllerin kullandığı değer tipidir; çizimi sade tutmak için gösterilmedi.
- Kenar bağdaştırıcıları (K-02 … K-05) merkezdeki **portları** gerçekleştirir; yön dışarıdan içeriye doğrudur. Bu Hafta 8'in konusu.

---

## 4. İki ayrıştırmanın karşılaştırması (H7-S10/S11, Parnas'ın KWIC örneğinin uyarlaması)

**Ayrıştırma A — iş adımlarına göre** (agent'a "fıstık alım sistemi yaz" dendiğinde tipik olarak çıkan yapı):

| Modül | Ne yapar |
|---|---|
| A-1 Kantar İşlemleri | Üretici kaydı, tartım, teslimata fiyat atama; tablolara doğrudan yazar |
| A-2 Kalite İşlemleri | Sınıf verme, değer hesabı, stok güncelleme; tablolara doğrudan yazar |
| A-3 Muhasebe İşlemleri | Avans, kesinti, ödeme; teslimat ve avans tablolarını doğrudan okur/yazar |
| A-4 Raporlar | Bütün tabloları doğrudan okur, toplamları ve kuralları kendi içinde **yeniden hesaplar** |

**Ayrıştırma B — kararlara göre:** Yukarıdaki M-01 … M-12 ve K-01 … K-05.

### Değişiklik senaryoları: kaç modül etkilenir?

| No | Değişiklik | A'da etkilenen | A | B'de etkilenen | B |
|---|---|---|---|---|---|
| D-1 | Kalite sınıfına göre farklı avans oranı *(hocanın örnek değişiklik talebi)* | A-3 (kural), A-2 (sınıf bilgisini avansa taşımak), A-4 (avans raporu yeniden hesap) | 3 | M-06 Avans Hesabı, M-02 Teslimat (sınıf bilgisini avansa sunmak) | 2 |
| D-2 | Yeni bir kesinti türü ya da oran değişikliği | A-3, A-4 | 2 | M-05 | 1 |
| D-3 | Kantar markası değişti | A-1 | 1 | K-02 | 1 |
| D-4 | Fiyat tartım anına değil ödeme anına göre belirlenecek | A-1 (fiyat atama), A-3 (ödeme), A-4 | 3 | M-03, M-02 (fiyatın bağlandığı an) | 2 |
| D-5 | "Gün" sabah 06:00'da başlayacak | A-1 (aynı gün, fiyat günü), A-3, A-4 (günlük rapor) | 3 | M-11 | 1 |
| D-6 | Aynı üretici aynı gün en fazla iki teslimat *(hocanın savunma örneği)* | A-1 | 1 | M-02 | 1 |
| D-7 | Avans, teslimat değerinin %40'ını geçemez *(hocanın savunma örneği)* | A-3 | 1 | M-06 | 1 |
| D-8 | Veritabanı değişti | A-1, A-2, A-3, A-4 | 4 | K-04 | 1 |
| D-9 | Stok parti bazında tutulacak | A-2, A-4 | 2 | M-08 | 1 |
| | **Toplam** | | **20** | | **11** |

"İyi bir ayrıştırmada her değişiklik nedeninin tek bir adresi vardır." (H7-S11)

**Dürüst not (H7-S11, S14):** D-3, D-6 ve D-7'de iki ayrıştırma arasında fark yok; D-1 ve D-4'te B'de de iki modül değişiyor. Bilgi gizleme her değişiklikte değil, **öngörülen** değişikliklerde kazandırır. Bu yüzden hangi değişikliklerin olası olduğunu müşteriye soruyoruz (aşağıda §5).

**A'nın asıl tehlikesi — sıkı bağlaşım (H7-S12):** A-4 kuralları kendi içinde yeniden uyguladığı için kesinti oranı A-3'te değişip A-4'te unutulursa **testler geçer ama rapor yanlış çıkar**. B'de Raporlama hesap yapmaz, M-05'e sorar.

---

## 5. Projede en çok değişecek üç karar (H7 ödevi, tahmin)

Hocanın notu (H7-S14): "Mühendisin işi, hangi değişikliklerin daha olası olduğunu tahmin edip ayrıştırmayı onlara göre yapmaktır. Bu tahmin de bir paydaş sorusudur." Bu tahminler **müşteri saati 4'te** sorulacak.

| Sıra | Değişmesi muhtemel karar | Neden muhtemel | Gizlendiği modül |
|---|---|---|---|
| 1 | Hak ediş, kesinti ve avans kuralları | Mevzuat ve firma politikası her sezon değişebilir; hocanın örnek değişiklik talebi de bu alanda ("kalite sınıfına göre farklı avans oranı") | M-05, M-06 |
| 2 | Fiyatın hangi anda geçerli olduğu ve nereden geldiği | Hocanın kendi örnek belirsizliği; piyasa uygulamaları değişebilir | M-03 |
| 3 | Kalite sınıfları ve ölçütleri | Sınıf sayısı ve ölçütler alıcı talebine göre değişir | M-04 |

---

## 6. SOLID ile ilişkisi (ezber değil, öz — H7-S21)

| İlke | Bu tasarımda nerede |
|---|---|
| Tek sorumluluk (uyum) | Her modül tek bir kararı gizliyor |
| Açık/kapalı (bilgi gizleme) | Yeni kesinti türü eklemek M-05'in içinde kalır; çağıranlar değişmez |
| Yerine geçebilme (sözleşme) | Sahte kantar, banka, saat ve depo gerçeklerinin yerine geçer; aynı sözleşmeye uyarlar |
| Arayüz ayrımı (düşük bağlaşım) | `mahsupEt` yalnızca Ödeme'ye, `ekle/çıkar` yalnızca Teslimat'a açık |
| Bağımlılığın tersine çevrilmesi | Merkez, kantar ve veritabanı gibi dış sistemlere değil, kendi tanımladığı portlara bağımlı |
