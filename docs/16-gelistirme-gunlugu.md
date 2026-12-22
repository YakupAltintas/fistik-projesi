# Geliştirme ve Doğrulama Günlüğü (Hafta 10)

**Hocanın sorusu (H10-S27):** "Bir test başarısız olunca önce sorun: Spesifikasyon mu yanlış, test mi yanlış, ürün mü yanlış? Bu sorunun cevabı, finaldeki hata kaynağı analizinizin malzemesidir."

Bu günlük o analizin ham malzemesidir. Her bulgu için kaynağı ve kanıtı yazılıdır.

---

## 1. Geliştirme turu 1 — 2026-12-07/08

| Adım | Kim | Sonuç |
|---|---|---|
| Bağlam paketi ve görevler (G-1 … G-7) | Ben | [15](15-gelistirme-baglam-paketi.md) |
| Test dosyalarının SHA-256 özeti (öncesi) | Ben | 15 dosya |
| Ürün kodu: `src/fistik/` (merkez 12 modül, kenar 3 bağdaştırıcı), `tests/birim/` | **Ayrı geliştirici agent oturumu** | ~1.760 satır ürün kodu, 51 birim testi |
| Agent'ın kendi raporu | Agent | Kabul paketi 104 geçti / 9 atlandı; 18 VARSAYIM; 8 spesifikasyon boşluğu |
| Test dosyalarının özeti (sonrası) | Ben | **15/15 aynı** — agent testlere dokunmadı |
| Bağımsız kabul koşusu (benim sunucum, benim veritabanım) | Ben | 1. koşu: 103 geçti, **1 kaldı**, 9 atlandı · 2. ve 3. koşu: **104 geçti**, 9 atlandı |
| Değişmez testi, 3 farklı Hypothesis tohumuyla | Ben | 3/3 geçti |
| İnsan onay noktaları (para, bölünmezlik, `float`, özel koşul araması) | Ben | §3 |
| Elle mutasyon denemesi (4 mutant) | Ben | **4/4 öldürüldü** (§4) |

**Atlanan 9 test:** AC-09'un 14:00:00 satırı (B-02), DM-1'in 7 "?" hücresi ve "Tartıldı × itiraz et" hücresi (sözleşmede itiraz işlemi yok). Hepsi kasıtlı; müşteri kararı gelince açılacak.

---

## 2. Bulgular ve kaynakları

| No | Bulgu | Kaynak | Kanıt | Ne yapıldı? |
|---|---|---|---|---|
| **B-G1** | Gerekçesiz düzeltmenin hata kodu: S-07 `GEREKCE_EKSIK` diyor, sözleşme taslağı ve test `ZORUNLU_ALAN_EKSIK` bekliyor | **Spesifikasyon** (iki belge birbirini tutmuyor) | Agent raporu; docs/09 satır 125 | docs/09 düzeltildi; sözleşme taslağı esas alındı |
| **B-G2** | Hata önceliği tanımsız (ör. Reddedildi teslimata gerekçesiz düzeltme: 422 mi, 409 mu?) | **Spesifikasyon** (boşluk) | Agent raporu | Agent'ın sırası (404 → 422 → 409) sözleşme taslağına taşındı (Hyrum: gözlenebilen davranışı sözleşmeye taşı) |
| **B-G3** | Genel kural "201 oluşturma" ama `PUT /fiyatlar` 200 | **Spesifikasyon** (taslak kendi içinde tutarsız) | Agent raporu | Genel kural netleştirildi |
| **B-G4** | Geçersiz sınıf adı, geçersiz tarih, eksik istek kimliği için hata kodu yok | **Spesifikasyon** (boşluk) | Agent raporu | `GECERSIZ_SINIF`, `GECERSIZ_TARIH` taslağa eklendi; bunlar için test henüz yok |
| **B-G5** | "Listelerde TC maskeli" kararı boşa düştü: hiçbir cevap TC içermiyor | **Spesifikasyon** (gereksiz karar) | Agent raporu | Hyrum tablosu "TC hiç dönmez" olarak güncellendi |
| **B-G6** | Düzeltmeyi yapan kişi bilinmiyor; agent gövdeye `kullanici` alanı ekledi | **Spesifikasyon** (kimlik/rol sözleşmede yok) | AC-26 "düzelten kişi görünür" | Hocaya sorulacak (12 §4 madde 2) |
| **B-G7** | İlk bağımsız koşuda değişmez testi kaldı: aynı TC iki kez kaydedilmiş görünüyor (INV-10) ve var olan bir teslimat bulunamıyor | **Doğrulama ortamı** (büyük olasılıkla) — ürün değil | Hypothesis "tekrarlanamayan hata" (FlakyFailure) dedi; aynı dizi elle 5 kez tekrarlandı, sistem her seferinde doğru davrandı; sonraki 2 tam koşu ve 3 tohum geçti | Aşağıda |

### B-G7 ayrıntısı: neden "ürün hatası" değil, neden yine de önemli

- Bulunan iki belirti de aynı şeyi gösteriyor: **veritabanı testin ortasında sıfırlanmış.** Ürünün kendisi bir kaydı silmez; sıfırlamayı yalnızca `/_test/sifirla` kancası yapar.
- O koşudan hemen önce aynı porta aynı veritabanı dosyasıyla bağlanan, yarıda kesilmiş iki deneme komutum vardı. Birinin sunucusunu kapattım; testleri hâlâ çalışıyor olabilir. **Bu kesin kanıtlanmadı**, yalnızca en güçlü açıklama.
- **Ders:** Test kancaları paylaşılan bir sunucuda tehlikelidir; iki test koşusu birbirinin verisini silebilir. Hafta 12'deki CI hattında her koşu **kendi sunucusu, kendi portu, kendi veritabanı** ile başlayacak.
- **Olumlu yanı:** Hata, örnek testlerin hiçbirinin göremeyeceği bir tutarsızlığı **özellik tabanlı testin** yakaladığını gösterdi (H6-S18: "Bazı değişmezler ancak eşzamanlılıkta bozulur").
- **Açık iş:** Ürünün aynı TC ile **eşzamanlı** iki kaydı reddettiği yalnızca agent'ın raporunda var (8 iş parçacığında 1 kabul). Kabul paketinde bunun testi yok; Hafta 11'de eklenecek.

**Test yanlış çıkan bulgu: yok.** Hiçbir testin beklenen değeri değiştirilmedi.

---

## 3. İnsan onay noktaları (doğrulayıcı incelemesi)

| Onay noktası | Bakılan yer | Sonuç |
|---|---|---|
| Para hesabında `float` | `src/` tamamı (arama) | Yok. Sayılar JSON'dan bile `float`'a dönüşmeden okunuyor (`parse_float=Decimal`); SQLite'ta tutarlar metin |
| Yuvarlama | `merkez/para.py` `kurusa_yuvarla` | `ROUND_HALF_UP`, kuruşa; değer ve kesinti ayrı ayrı (ADR-006) |
| Kesinti sırası | `merkez/hakedis.py` | Kesinti değer üzerinden, avanstan **önce** (V-12) |
| Avans mahsubu | `merkez/avans.py` `mahsup_et` | Düşülen = min(açık avans, hak ediş); en eski avanstan başlıyor (VARSAYIM, DM-2 ile tutarlı) |
| Ödemenin bölünmezliği | `merkez/odeme.py`, `merkez/kullanim.py`, `kenar/sqlite_depo.py` | Tek iş birimi, `BEGIN IMMEDIATE`, hata olursa `ROLLBACK`; `odeme.teslimat_id UNIQUE` (ADR-004) |
| Test girdilerine özel koşul | `src/` içinde 12.5, 4900, 3034, 300.45, 200000, 12345678901 araması | Yalnızca açıklama satırlarında (docstring) geçiyor, hiçbir koşulda yok |
| Mimari sınır | Agent'ın `tests/birim/test_mimari.py`'si + elle bakış | Merkez `fastapi`/`sqlite3`/saat import etmiyor (ADR-001) |
| Yeni bağımlılık | `requirements.txt` | Yalnızca `fastapi`, `uvicorn`, `pydantic` — üçü de bilinen, doğru adlı paketler |

---

## 4. Elle mutasyon denemesi (Hafta 11'e hazırlık)

Ürün kodunun bir **kopyasına** tek bir hata yerleştirildi, kopya ayrı portta çalıştırıldı ve kabul paketi koşuldu. Asıl koda dokunulmadı.

| Mutant | Değişiklik | Sonuç | İlk yakalayan test |
|---|---|---|---|
| M1 | Yarım yukarı → bankacı yuvarlaması (`ROUND_HALF_EVEN`) | **Öldürüldü** | `test_ac22_kurus_yuvarlamasi[AC-22]` |
| M2 | Avans sınırı `>` → `>=` (tam 50.000 reddedilir) | **Öldürüldü** | `test_ac18_avans_siniri[tam-sinir]` |
| M3 | Mahsupta `min` yok (avansın tamamı düşülür) | **Öldürüldü** | `test_karar_tablosu[K4-sinir]` |
| M4 | Kesinti oranı %2 → %20 | **Öldürüldü** | `test_dm2_05_…` |

Mutasyon skoru (bu küçük örnekte): **4/4**. Hafta 11'de mutmut ile bütün kod üzerinde ölçülecek ([13](13-dogrulama-paketi.md) §5'teki tahmin tablosuyla karşılaştırılacak).

---

## 5. Sonraki tur için açık işler

| No | İş | Durum |
|---|---|---|
| 1 | Eşzamanlı aynı TC kaydı ve eşzamanlı avans testleri (INV-10, INV-04) | **Yapıldı** (2026-12-08) — `test_eszamanlilik.py`; ödeme ile avansın aynı anda geldiği INV-05 testi de eklendi |
| 2 | `GECERSIZ_SINIF`, `GECERSIZ_TARIH` ve hata önceliği testleri | **Yapıldı** (2026-12-08) — `test_sozlesme_hatalari.py` |
| 3 | Agent'ın 18 VARSAYIM'ını müşteri cevaplarıyla karşılaştırmak | Açık — müşteri cevapları bekleniyor |
| 4 | Hocanın sözleşmesi gelince `kenar/api.py` ve `tests/kabul/surucu.py` | Açık — ADR-008 |

**Bağımsızlık notu (dürüstlük için):** Madde 2'deki kurallar (hata önceliği, ek kodlar) agent'ın **boşluk bildirdiği** yerlerdi. Kararı ben verip spesifikasyona yazdım; testler spesifikasyondaki bu metinden türetildi. Yine de kararlar agent'ın seçtiği sırayla aynı. Bu yüzden bu testler "agent'tan bağımsız kâhin" sayılmaz, yalnızca **regresyon** (davranışı sabitleme) testidir. Para ve durum kurallarının testleri ise koddan önce yazıldığı için bağımsızdır.

---

## 6. Doğrulama turu 2 — yeni testler (2026-12-08)

| Adım | Sonuç |
|---|---|
| Yeni testler (27 adet): `test_eszamanlilik.py` 13, `test_sozlesme_hatalari.py` 14 | 27/27 geçti |
| Tam paket, yalıtılmış sunucuyla (`scripts/kabul_kos.py`), 2 kez | **131 geçti, 9 kasıtlı atlandı** — iki koşuda da |
| Ürün kodu | Değişmedi (bu tur yalnızca test eklendi) |

**Yeni testleri sınamak için iki mutant daha** (yalnızca kopya kodda):

| Mutant | Değişiklik | Sonuç | Yorum |
|---|---|---|---|
| M5 | Yazma kilidi yok: `BEGIN IMMEDIATE` → `BEGIN` | **Öldürüldü** — `test_inv10_eszamanli_ayni_tc_kaydi[3]` | Hata 5 tekrardan yalnızca birinde göründü. Tekrarın neden gerekli olduğunu gösteriyor (H5-S12) |
| M6 | Veritabanındaki TC `UNIQUE` kısıtı kaldırıldı | **Yaşadı** | **Eşdeğer mutant:** Yazma kilidi her kaydı sıraya koyduğu için uygulamadaki "bu TC var mı?" denetimi zaten yetiyor. Dışarıdan görülen davranış değişmiyor, bu yüzden kara kutu testi bunu **ilke olarak** yakalayamaz. Kısıt ikinci savunma hattıdır (ADR-004'teki "son savunma" mantığı); yalnızca kilit de bozulursa önem kazanır. |

**Toplam elle mutasyon skoru:** 5 öldürüldü / 6 (1 eşdeğer). Eşdeğer mutantı dışarıda bırakınca 5/5. Hafta 11'de mutmut ile ölçülecek; M6 gibi mutantlar orada da "yaşayan" görünecek ve tek tek eşdeğer olup olmadıkları incelenecek. *(Hafta 11 notu: mutmut Windows'ta çalışmadığı için kendi betiğimiz kullanıldı, §7.2.)*

---

## 7. Hafta 11 — kapsam ve mutasyon ölçümü (2026-12-08)

### 7.1 Kapsam (`scripts/kapsam.py`)

Kara kutu kabul paketi, sunucuyla aynı süreçte `coverage` altında koşuldu (satır + dal).

| Dosya | İlk ölçüm (140 test) | Yeni testlerden sonra (154 test) |
|---|---|---|
| `merkez/uretici.py` | %87 | %97 |
| `merkez/takvim.py` | %80 | %80 |
| `kenar/api.py` | %86 | %88 |
| `uygulama.py` | %85 | %85 |
| Diğer dosyalar | %90–100 | %90–100 |
| **Toplam** | **%92,5** | **%93,6** |

Kapsam yalnızca "hangi satır çalıştı" sorusunu cevaplar; sonucun **denetlenip denetlenmediğini** söylemez. Aşağıda görüleceği gibi %92,5 kapsamda 28 mutant yaşadı. Bu yüzden kapsam tek başına kalite ölçüsü olarak kullanılmadı (Goodhart: kapsam hedef olursa ölçü olmaktan çıkar).

`takvim.py`'deki %80'in nedeni ölü kod: `ayni_gun()` hiçbir yerden çağrılmıyor (bkz. mutant #58).

### 7.2 Neden mutmut değil, kendi betiğimiz (`scripts/mutasyon.py`)

mutmut 3.x Windows'ta çalışmıyor. Süreç başlatmak için `fork` kullanıyor (Windows'ta yok) ve testleri **aynı süreçte** koşuyor. Bizim testlerimiz ise kara kutu: ürünü HTTP üzerinden, ayrı bir sunucu sürecinde sınıyor. Bu yüzden küçük bir AST mutasyon betiği yazıldı:

- **İşleçler:** karşılaştırma değiştirme (`<` ↔ `<=` vb.), aritmetik, `not` kaldırma, ad değiştirme (`ROUND_HALF_UP`, `min`/`max`, `topla`/`cikar`, `True`/`False`), sabit değiştirme, `raise` → `pass`.
- **Kapsam:** `src/fistik/merkez/*.py` (para kuralları burada). `portlar.py`, `hatalar.py` ve `__init__.py` hariç.
- **Her mutant için:** kodun kopyası, kendi portunda yeni sunucu, `pytest -x`. Sonuç ÖLDÜ, YAŞADI ya da GEÇERSİZ olur.
- **Bilinen sınır:** `ROUND_HALF_UP` adı değiştirilirken `import` satırındaki ad da değişiyor ve kod hiç açılmıyor. Bu iki mutant (#48, #54) **GEÇERSİZ** sayıldı, skora katılmadı. Aynı kural Hafta 9'da elle denendi ve öldü (AC-22, AC-22b).

### 7.3 İlk koşu: 100 mutant

| Sonuç | Sayı |
|---|---|
| Öldü | 70 |
| Yaşadı | 28 |
| Geçersiz | 2 |
| **Skor** (öldü / (öldü + yaşadı)) | **%71,4** |

### 7.4 Yaşayan 28 mutantın tek tek incelenmesi

Her mutant için soru şu: "Bu değişikliği **dışarıdan** (sözleşmeden) görmek mümkün mü? Mümkünse spesifikasyon beklenen davranışı söylüyor mu?"

**A. Eşdeğer: dışarıdan hiçbir fark yok (13 mutant)**

| No | Yer | Değişiklik | Neden eşdeğer |
|---|---|---|---|
| #1 | avans.py:23 | sınır `50000.00` → `50000.001` | Tutarlar 2 basamaklı. 50.000,00 hâlâ kabul, 50.000,01 hâlâ red (AC-18 iki tarafı da sınıyor) |
| #14 | avans.py:98 | `kalan_hak <= 0` → `< 0` | Hak ediş 0'ken döngü bir tur fazla döner ama `min(kalan, 0) = 0` düşer; hiçbir değer değişmez |
| #17 | avans.py:81 | `Avans(0, …)` → `Avans(1, …)` | Yer tutucu numara; gerçek numarayı veritabanı verir |
| #41 | odeme.py:50 | `Odeme(0, …)` → `Odeme(1, …)` | Aynı |
| #83 | teslimat.py:142 | `Teslimat(no=0, …)` → `no=1` | Aynı |
| #42 | odeme.py:54 | UNIQUE yakalanınca `raise ZATEN_ODENDI` → `pass` | Yazma kilidi altında önceki "zaten ödendi mi?" denetimi her zaman önce yakalıyor. Hafta 10'daki M6 ile aynı: ikinci savunma hattı |
| #92 | uretici.py:51 | Uygulamadaki "TC var mı?" denetiminin `raise`'i | Denetim kalkınca kayıt veritabanının UNIQUE kısıtına çarpıyor, aynı hata (`URETICI_ZATEN_KAYITLI`) dönüyor |
| #99 | uretici.py:55 | UNIQUE yakalanınca `raise` → `pass` | #92'nin tersi: uygulama denetimi önce yakalıyor. **İki savunma birbirini örtüyor; ikisi de tek başına yetiyor** |
| #47 | para.py:17 | ara hesap hassasiyeti 100 → 101 basamak | Tutarlar 100 basamağa hiç yaklaşmıyor |
| #52 | para.py:85 | `_sifir_normal`: `d == 0` → `d != 0` | Mutantta negatif sayıların işareti atılıyor, ama sistemde gösterilen hiçbir para ya da ağırlık negatif olamıyor (INV-01…03). Yalnızca "-0.00" yazımı farklılaşabilirdi; bu sistemdeki Decimal işlemleri -0 üretmiyor |
| #73, #81 | teslimat.py:192, 202 | `fiyat_bagla` sayacı 0 → 1, `+= 1` → `+= 2` | Dönüş değeri hiçbir yerde kullanılmıyor (`kullanim.py:60`) |
| #86 | teslimat.py:196 | `durum == SINIFLANDIRILDI and deger is not None` → `!=` | Gereksiz bir koruma: değeri olan her teslimatın fiyatı da vardır ve bir üst satırda zaten atlanıyor |

**B. Ölü kod (1 mutant)**

| No | Yer | Not |
|---|---|---|
| #58 | takvim.py:31 | `ayni_gun()` hiç çağrılmıyor. Silinmesi agent'a önerilecek (ürün kodu doğrulayıcı oturumunda değiştirilmez, docs/15) |

**C. Sözleşmede görünmeyen iç durum (1 mutant)**

| No | Yer | Not |
|---|---|---|
| #8 | avans.py:88 | Avansın `ACIK` / `KISMEN_MAHSUP` durumu (DM-2) API'den okunamıyor; yalnızca toplam `acikAvans` görünüyor. Kara kutu testi bunu ilke olarak göremez. DM-2'nin dışarıdan görünmesi gerekiyorsa bu bir **sözleşme kararıdır** (hocanın sözleşmesine bakılacak) |

**D. Spesifikasyon ayırt etmiyor: açık karar (3 mutant)**

| No | Yer | Kodun davranışı | Mutantta | Spesifikasyon |
|---|---|---|---|---|
| #3 | avans.py:52 | boş `tutar` → `ZORUNLU_ALAN_EKSIK` | `GECERSIZ_TUTAR` | S-05 ve sözleşme satırı yalnızca `GECERSIZ_TUTAR` sayıyor |
| #66 | teslimat.py:103 | boş ağırlık → `ZORUNLU_ALAN_EKSIK` | `GECERSIZ_AGIRLIK` | S-02 ve sözleşme yalnızca `GECERSIZ_AGIRLIK` sayıyor |
| #35 | kalite.py:33 | boş sınıf → `ZORUNLU_ALAN_EKSIK` | `GECERSIZ_SINIF` | `test_gecersiz_sinif[]` bilerek ikisini de kabul ediyor |

Her iki durumda da sonuç 422 ve "hiçbir şey değişmez". Kod daha ayrıntılı bir karar vermiş, ama bu karar spesifikasyonda yok. **Testi koda bakarak sıkılaştırmak, beklenen değeri koddan almak olur** (Hafta 10 kuralı). Önerilen genel kural: *"Boş ya da eksik zorunlu alan → `422 ZORUNLU_ALAN_EKSIK`; dolu ama geçersiz değer → alana özgü kod."* **Bu kuralı onaylamak bana ait.** → **Onaylandı (2026-12-08), sonuç §7.7.**

**E. Test kancası sessizce atlanıyordu (2 mutant) — test altyapısı düzeltildi**

| No | Yer | Ne oldu |
|---|---|---|
| #61, #62 | takvim.py:46 (`an_coz`) | Bu işlev yalnızca `PUT /_test/saat` kancasında kullanılıyor. Mutant kancayı bozunca `conftest.py` "sözleşmede saat kancası yok" diye saatli testleri **atlıyordu**; paket yine yeşil görünüyordu |

Hocanın sözleşmesinde kanca yoksa atlamak doğru davranış. Ama kancanın **var olduğunu bildiğimiz** koşularda (kendi sunucumuz) atlama bir hatayı gizliyor. Düzeltme: `FISTIK_KANCALAR_ZORUNLU=1` iken kanca çalışmazsa test **hata** veriyor. `kabul_kos.py`, `kapsam.py` ve `mutasyon.py` bunu açıyor; Hafta 12 CI hattı da açacak.

**F. Gerçek test boşlukları (8 mutant) — `tests/kabul/test_mutasyon_bosluklari.py` (14 test)**

| No | Yer | Eksik olan | Dayanak (beklenen değerin kaynağı) | Eklenen test |
|---|---|---|---|---|
| #90, #91 | uretici.py:45, 47 | Boş ad ve telefon hiç denenmemişti | S-01 ön koşulu + sözleşme `422 ZORUNLU_ALAN_EKSIK` | `test_s01_ad_ve_telefon_zorunlu` (4 durum) |
| #94 | uretici.py:70 | Kayıtsız üretici numarası hiç denenmemişti (mutantta 500 hatası) | Sözleşme: teslimatlar uç noktası `404 URETICI_BULUNAMADI`; avans için genel "404 kayıt yok" kuralı | `test_olmayan_ureticinin_teslimatlari`, `test_olmayan_ureticiye_avans_verilemez` |
| #24, #25, #30 | fiyat.py:84–86 | `GET /fiyatlar/{tarih}` yalnızca **başarısız** olacağı durumda çağrılıyordu; başarılı okuma hiç denetlenmemişti | Sözleşme: `200 {tarih, fiyatlar}` · `404 FIYAT_BULUNAMADI`; "PUT aynı günün fiyat sürümünü yeniler" | `test_girilen_fiyat_okunur`, `test_fiyati_olmayan_gun`, `test_ayni_gun_ikinci_fiyat_girisi_gecerli_olani_yeniler` |
| #63 | takvim.py:15 | Türkiye saat dilimi +3 → +4 fark edilmiyordu; bütün testler gündüz saatlerindeydi | V-04: "Gün = Türkiye saatiyle 00:00:00–23:59:59" | `test_v04_gun_siniri_turkiye_saati` (23.30 TR, aynı an UTC ile, ertesi gün 00.30) |
| #20 | avans.py:103 | Mahsupta kalan hak ediş **azalacağına artıyordu**; testlerde hep tek avans vardı | S-06: `dusulen = min(acik_avans, hak_edis)`; V-12: kalan avans devreder | `test_s06_birden_cok_acik_avans_hak_edisi_asinca` (3.000 + 3.000, hak ediş 4.900 → düşülen 4.900, kalan 1.100), `test_s06_iki_odemeyle_iki_avans_kapanir` |

**Ders:** En öğretici boşluk #20. Ödeme karar tablosu (K1–K4) sınırları dikkatle sınıyordu ama hepsinde **tek** avans vardı. "Kaç açık avans?" (0, 1, birden çok) bir denklik sınıfı olarak hiç düşünülmemişti. Kapsam bunu gösteremezdi, çünkü o satır her testte zaten çalışıyordu.

**Sözleşmeye yapılan tek ekleme:** Avans satırına `404 URETICI_BULUNAMADI` yazıldı (docs/12 §4). Bu yeni bir karar değil; §4'teki genel kuralın ("404 kayıt yok", "yoldaki kaynak yok önce") o satırda açıkça yazılması. Yine de §5'teki bağımsızlık notu burada da geçerli: kod bu davranışı zaten gösteriyordu.

### 7.5 İkinci koşu (yeni testlerle)

Aynı 100 mutant, aynı betikle, yeni testlerle yeniden koşuldu. Tam rapor: [mutasyon-raporu-h11.md](mutasyon-raporu-h11.md).

| Sonuç | İlk koşu | İkinci koşu |
|---|---|---|
| Öldü | 70 | **80** |
| Yaşadı | 28 | 18 |
| Geçersiz | 2 | 2 |
| **Ham skor** | %71,4 | **%81,6** |
| Eşdeğer (A, 13) ve ölü kod (B, 1) çıkarılınca | — | **80 / 84 = %95,2** |

- F grubundaki 8 mutantın **hepsi** ve E grubundaki 2 mutant öldü (E: kanca artık atlanmıyor, hata veriyor).
- Yaşayan 18 mutantın hepsi §7.4'te A–D gruplarında tek tek gerekçelendirildi: 13 eşdeğer, 1 ölü kod, 1 sözleşmede görünmeyen iç durum (C), 3 açık karar (D). Yeni sürpriz yok.
- Kabul paketi: **154 test, 145 geçti, 9 kasıtlı atlandı** (`scripts/kabul_kos.py`). Kapsam %93,6.

**%100 hedeflenmedi.** Eşdeğer mutantları "öldürmek" için koda bakarak test yazmak gerekirdi (ör. yer tutucu numarayı sınamak). Bu, testi spesifikasyondan değil gerçekleştirmeden türetmek ve Goodhart'ın tarif ettiği ölçüyle oynamak olurdu.

### 7.6 Ürüne dokunuldu mu?

Hayır. Bu turda yalnızca testler, test altyapısı (`conftest.py`, betikler) ve belgeler değişti. Bir sonraki geliştirme turunda agent'a iletilecek öneriler (docs/15 süreciyle):

1. `takvim.ayni_gun()` ölü kod, silinebilir.
2. `fiyat_bagla()`'nın dönüş değeri kullanılmıyor; ya kullanılsın ya hiç dönmesin.
3. D grubundaki kural onaylandı (§7.7); ürün değişmedi, çünkü kod zaten öyle davranıyordu.

### 7.7 Boş alan kuralı onaylandı (2026-12-08)

**Karar (benim):** *"Boş (`""` ya da yalnızca boşluk), `null` ya da hiç gönderilmemiş zorunlu alan → `422 ZORUNLU_ALAN_EKSIK`. Dolu ama geçersiz değer → alana özgü kod."* İstisna: fiyat girişinde eksik sınıf fiyatı AC-13'teki `EKSIK_SINIF_FIYATI` ile kalır.

Sıra (Hafta 11'in "önce spesifikasyon" kuralı):

1. **Spesifikasyon:** docs/12 §4 genel kurallara yazıldı; teslimat tart, sınıf ver ve avans ver satırlarına `422 ZORUNLU_ALAN_EKSIK` eklendi. docs/09'da S-02, S-04, S-05 ve S-07'nin "ön koşul bozulursa" satırları güncellendi.
2. **Testler** (`test_sozlesme_hatalari.py`, 15 yeni test): boş / boşluk / `null` için avans tutarı, tartımda brüt ve dara, sınıf, düzeltmede brüt. Her testte hata kodu **ve** "hiçbir şey değişmez" denetleniyor.
3. **Var olan bir testin beklenen değeri daraltıldı:** `test_gecersiz_sinif[""]` boş sınıf için iki kodu da kabul ediyordu. Bu durum artık yeni kurala giriyor ve `test_bos_alan_sinif`'e taşındı. `test_gecersiz_sinif` yalnızca **dolu ama geçersiz** adları (`DORDUNCU`, `birinci`, `1`) sınıyor ve artık yalnızca `GECERSIZ_SINIF` kabul ediyor. Bu değişiklik koddan değil, spesifikasyondaki yeni kuraldan geldi.
4. **Ürün:** değişmedi.

**Bağımsızlık notu:** Kural, kodun zaten gösterdiği davranışla aynı. Bu yüzden bu 15 test, §5'teki hata önceliği testleri gibi **regresyon** testidir, bağımsız kâhin değildir. Kuralı seçerken kodun ne yaptığını biliyordum. Savunmada bunu açıkça söyleyeceğim. Kuralın gerekçesi koddan bağımsız: istemci "alanı unuttum" ile "yanlış değer girdim" durumlarını ayırt edebilmeli; S-01 ve S-07 bu ayrımı zaten yapıyordu, kural bunu bütün işlemlere genişletti.

| Ölçüt | Sonuç |
|---|---|
| Kabul paketi | **168 test: 159 geçti, 9 kasıtlı atlandı** |
| Kapsam (satır + dal) | **%94,0** (avans.py %96, teslimat.py %98) |
| Mutantlar #3, #35, #66 | **Üçü de öldü** (`--dosya` ile avans.py, kalite.py, teslimat.py yeniden koşuldu: kalite.py %100) |
| Toplam mutasyon (100 mutant) | **83 öldü / 15 yaşadı / 2 geçersiz → ham skor %84,7** |
| Eşdeğer (13) ve ölü kod (1) çıkarılınca | **83 / 84 = %98,8**. Yaşayan tek "gerçek" mutant #8: avansın iç durumu sözleşmeden görünmüyor (§7.4-C) |

**Üç koşunun özeti:**

| Koşu | Öldü | Yaşadı | Ham skor | Kabul testi |
|---|---|---|---|---|
| 1. İlk ölçüm | 70 | 28 | %71,4 | 140 |
| 2. Boşluk testleriyle (§7.4-F, E) | 80 | 18 | %81,6 | 154 |
| 3. Boş alan kuralıyla (§7.7) | 83 | 15 | **%84,7** | 168 |
