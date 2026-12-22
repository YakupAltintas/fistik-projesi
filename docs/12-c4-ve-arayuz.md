# C4 Çizimleri, Arayüz Sözleşmesi Taslağı ve Hyrum Notları

**Hafta 9 bağlantısı:** C4 modeli bir sistemi dört yakınlaştırma düzeyinde çizer: bağlam, kapsayıcı, bileşen, kod (Simon Brown, c4model.com). Hoca ara teslim için **bağlam ve kapsayıcı** düzeyinde iki çizim öneriyor (H9-S11). Bileşen düzeyi Hafta 7'deki modül listesidir; dördüncü düzey (kod) çizilmez.

> "Kapsayıcı" burada Docker'daki kapsayıcı değildir: **ayrı çalışan bir program ya da veri deposu** demektir.

---

## 1. Düzey 1 — Bağlam

Bu düzey Hafta 5'teki [kapsam diyagramıdır](04-kapsam-diyagrami.md). Aşağıda C4 gösterimiyle yeniden çizildi: kişiler, sistem ve dış sistemler; **her ok etiketli** (ara teslim kontrol listesi, H9-S26).

```mermaid
flowchart LR
    U["👤 Üretici<br/>(fıstık getirir, ödeme alır)"]
    KG["👤 Kantar görevlisi"]
    KU["👤 Kalite uzmanı"]
    YO["👤 Yönetici"]
    MU["👤 Muhasebe"]

    S[["Siirt Fıstığı Alım ve<br/>Üretici Ödeme Sistemi<br/>[Yazılım sistemi]"]]

    KC["Kantar cihazı<br/>[Dış sistem — B-06]"]
    BA["Banka<br/>[Dış sistem — B-23, kapsam dışı]"]

    KG -->|"üretici kaydeder, teslimat tartar,<br/>tartım düzeltir"| S
    KU -->|"kalite sınıfı / ret verir"| S
    YO -->|"günlük fiyatları girer, rapor alır"| S
    MU -->|"avans verir, ödemeyi onaylar,<br/>ödeme dökümü alır"| S
    S -->|"tartım fişi, ödeme dökümü"| U
    KC -.->|"brüt ağırlık okuması<br/>(ilk sürümde elle girilir)"| S
    S -.->|"ödeme talimatı<br/>(V-13: ödeme sistem dışında)"| BA

    classDef dis fill:#eee,stroke:#999,stroke-dasharray: 5 5,color:#555
    class KC,BA dis
```

**Not:** Üretici sistemi doğrudan kullanmıyor (V-18); bilgi ona kâğıt fiş ya da döküm olarak ulaşıyor. Üreticinin kendi hesabını görmesi bir seçenek olarak açık (B-34 (c)).

---

## 2. Düzey 2 — Kapsayıcı

Sistemin içinde **ayrı çalışan programlar ve veri deposu** görünür; dış sistemler gri kalır.

```mermaid
flowchart TB
    KG["👤 Kantar görevlisi"]
    KU["👤 Kalite uzmanı"]
    YO["👤 Yönetici"]
    MU["👤 Muhasebe"]
    GT["🧪 Gizli kabul testleri<br/>(hocanın test paketi)"]

    subgraph SIS["Siirt Fıstığı Alım ve Üretici Ödeme Sistemi"]
        WEB["Web arayüzü<br/>[Kapsayıcı: tarayıcıda çalışan sayfalar]<br/>Rol bazlı ekranlar; ilk sürümde<br/>FastAPI'nin otomatik Swagger ekranı"]
        API["Sunucu uygulaması<br/>[Kapsayıcı: Python 3.11 + FastAPI]<br/>Modüler monolit, içi hexagonal<br/>(ADR-001, ADR-002)"]
        DB[("Veritabanı<br/>[Kapsayıcı: SQLite dosyası]<br/>üreticiler, teslimatlar, fiyatlar,<br/>avanslar, ödemeler, stok, iz kaydı<br/>(ADR-003)")]
    end

    KC["Kantar cihazı<br/>[Dış sistem]"]
    BA["Banka<br/>[Dış sistem]"]

    KG -->|"kullanır (HTTPS)"| WEB
    KU -->|"kullanır (HTTPS)"| WEB
    YO -->|"kullanır (HTTPS)"| WEB
    MU -->|"kullanır (HTTPS)"| WEB
    WEB -->|"JSON / HTTP istekleri<br/>(arayüz sözleşmesi)"| API
    GT -->|"JSON / HTTP istekleri<br/>(aynı arayüz sözleşmesi)"| API
    API -->|"okur / yazar, tek işlem<br/>(SQL, ADR-004)"| DB
    KC -.->|"ağırlık okuması<br/>(Kantar portu, K-02)"| API
    API -.->|"ödeme talimatı<br/>(Banka portu, K-03 — kapsam dışı)"| BA

    classDef dis fill:#eee,stroke:#999,stroke-dasharray: 5 5,color:#555
    class KC,BA dis
```

**Neden bu kutular?**

| Kapsayıcı | Neden ayrı bir kutu? | İlgili karar |
|---|---|---|
| Sunucu uygulaması | Bütün iş kuralları tek programda; tek veritabanı işlemiyle bölünmez ödeme | ADR-001, ADR-004 |
| Veritabanı | Verinin program çökünce kaybolmaması; benzersizlik kısıtı | ADR-003 |
| Web arayüzü | Kullanıcılar tarayıcıdan çalışır; iş kuralı **içermez**, yalnızca sözleşmeyi çağırır | Sınır kuralları (11-mimari §2) |
| *(yok)* Kantarda yerel program | Yemekhane örneğindeki turnike gibi çevrimdışı çalışan bir kantar programı **bilinçli olarak çizilmedi**: kesinti politikası müşteri kararına bağlı (B-36, KS-04). Müşteri "kantar durmasın" derse bu kutu eklenir ve yeni bir ADR yazılır. | KS-04, Ö-2 |

**Gizli testler neden çizimde?** Hocanın testleri sistemi web arayüzünü değil, doğrudan **arayüz sözleşmesini** kullanarak sınar. Bu yüzden sözleşmeye uymak, arayüzün güzelliğinden daha önemlidir.

---

## 3. Düzey 3 — Bileşen (sunucu uygulamasının içi)

Hafta 7'deki modül listesi ([10-moduller.md](10-moduller.md)) ve Hafta 8'deki portlar ([11-mimari-ve-kalite.md](11-mimari-ve-kalite.md)). Oklar "kullanır" demektir; döngü yoktur. M-12 Para ve Ağırlık bütün merkez modüllerin kullandığı değer tipidir; çizimi sade tutmak için okları çizilmedi.

```mermaid
flowchart TB
    subgraph KENAR_GIRIS["Kenar — giriş bağdaştırıcıları"]
        K01["K-01 API<br/>(FastAPI yolları, istek/cevap şemaları)"]
    end

    subgraph MERKEZ["Merkez — iş kuralları (dış dünyayı bilmez)"]
        M10["M-10 Yetki"]
        M01["M-01 Üretici Kaydı"]
        M02["M-02 Teslimat<br/>(durum makinesi DM-1)"]
        M03["M-03 Fiyat Defteri"]
        M04["M-04 Kalite Kuralları"]
        M05["M-05 Hak Ediş Kuralları"]
        M06["M-06 Avans Hesabı<br/>(DM-2)"]
        M07["M-07 Ödeme<br/>(derin: ödemeYap)"]
        M08["M-08 Stok"]
        M09["M-09 Raporlama"]
        M11["M-11 Takvim"]
        M12["M-12 Para ve Ağırlık"]
    end

    subgraph KENAR_CIKIS["Kenar — çıkış bağdaştırıcıları (portları merkez tanımlar)"]
        K02["K-02 Kantar"]
        K03["K-03 Banka"]
        K04["K-04 Kalıcılık (SQLite)"]
        K05["K-05 Saat"]
    end

    K01 --> M10
    K01 --> M01 & M02 & M03 & M06 & M07 & M09
    M02 --> M01 & M03 & M04 & M05 & M08 & M11
    M07 --> M02 & M05 & M06
    M06 --> M01
    M03 --> M11
    M09 --> M01 & M02 & M06 & M08
    M02 -.->|"Depo portu"| K04
    M07 -.->|"Depo portu"| K04
    M11 -.->|"Saat portu"| K05
    M02 -.->|"Kantar portu"| K02
    M07 -.->|"Banka portu"| K03
```

**Kontrol yöntemi (H9-S10):** Agent kod ürettikten sonra bu çizimi koddan yeniden çıkaracağız (import'lara bakarak). Çizim bu şekille uyuşmuyorsa sorun kodda değil, **yapıdadır**: ör. M-09 Raporlama'nın K-04'ü doğrudan çağırması ya da merkezdeki bir modülün `fastapi` import etmesi. Hafta 12'de bu denetim CI hattına bağımlılık kuralı olarak eklenecek.

---

## 4. Arayüz sözleşmesi taslağı

> ⚠️ **Bu bizim taslağımızdır, hocanın arayüz sözleşmesi değildir.** Gerçek sözleşme elimize geçince bu bölüm silinip onunla değiştirilecek. Gizli testler (%30) **onun** üzerinden çalışır.
> Taslağın amacı: (1) kara kutu testlerini yazabilmek, (2) sözleşmede hangi kararların yer alması gerektiğini görmek. Testler bu taslağa doğrudan değil, bir **sürücü** katmanı üzerinden bağlanır ([13-dogrulama-paketi.md](13-dogrulama-paketi.md) §1); sözleşme değişince yalnızca sürücü değişir.

**Genel kurallar (taslak):**
- Biçim: JSON / HTTP. Belge: OpenAPI (FastAPI otomatik üretir).
- **Para** ve **ağırlık** JSON'da **metin** olarak gider: `"186000.00"`, `"500.0"` (bkz. §5, ADR-006). Sayı olarak gönderilirse istemci tarafında `float`'a dönüşür.
- Zaman: ISO 8601, Türkiye saati: `"2026-09-15T14:00:00+03:00"` (V-04).
- Hata cevabı: `{ "hata": "<KOD>", "mesaj": "<insan için açıklama>" }` — istemciler **yalnızca `hata` koduna** bakmalı.
- HTTP kodları: `201` yeni kayıt (üretici, teslimat, avans, ödeme) · `200` başarılı (fiyat girişi dahil: `PUT` aynı günün fiyat sürümünü yeniler) · `404` kayıt yok · `409` duruma aykırı ya da çakışma · `422` geçersiz girdi.
- **Hata önceliği** (birden çok hata aynı anda varsa ilk olan döner; Hafta 10'da eklendi): yoldaki kaynak yok (`404`) → girdi geçersiz (`422`) → durum ya da çakışma (`409`). Ör. Reddedildi bir teslimata gerekçesiz düzeltme → `422 ZORUNLU_ALAN_EKSIK`.
- **Ek hata kodları** (kabul kriterlerinde yok, Hafta 10'da eklendi): `GECERSIZ_SINIF` (bilinmeyen sınıf adı) · `GECERSIZ_TARIH` (YYYY-AA-GG değil) · eksik `istekKimligi` ya da bozuk JSON → `ZORUNLU_ALAN_EKSIK`.
- **Boş alan kuralı** (Hafta 11'de eklendi, kullanıcı onayı 2026-12-08; [16](16-gelistirme-gunlugu.md) §7.4-D): Boş (`""` ya da yalnızca boşluk), `null` ya da hiç gönderilmemiş zorunlu alan → `422 ZORUNLU_ALAN_EKSIK`. Dolu ama geçersiz değer → alana özgü kod (`GECERSIZ_TUTAR`, `GECERSIZ_AGIRLIK`, `GECERSIZ_SINIF` …). **İstisna:** fiyat girişinde bir sınıfın fiyatının eksik olması AC-13'teki `EKSIK_SINIF_FIYATI` ile karşılanır; bu kural onu değiştirmez.
- Tartım düzeltmede düzelten kişi şimdilik gövdedeki isteğe bağlı `kullanici` alanından alınır (madde 2'deki soru cevaplanınca değişecek).
- Ödeme ve avans isteklerinde `istekKimligi` zorunlu (ADR-004, AC-19).

| İşlem | İstek | Başarılı cevap | Hata cevapları | Sözleşme / AC |
|---|---|---|---|---|
| Üretici kaydet | `POST /ureticiler` `{tcKimlikNo, ad, telefon}` | `201 {ureticiNo}` | `409 URETICI_ZATEN_KAYITLI` · `422 GECERSIZ_TC` · `422 ZORUNLU_ALAN_EKSIK` | S-01 · AC-01…03 |
| Üretici sorgula | `GET /ureticiler?tc=…` | `200 {ureticiNo, ad, telefon, acikAvans}` | `404 URETICI_BULUNAMADI` | AC-01, 02, 17 |
| Teslimat tart | `POST /teslimatlar` `{tcKimlikNo, brutKg, daraKg}` | `201 {teslimatNo, durum:"TARTILDI", netKg, birimFiyatlar}` (`birimFiyatlar` fiyat yoksa `null`) | `404 URETICI_BULUNAMADI` · `422 GECERSIZ_AGIRLIK` · `422 ZORUNLU_ALAN_EKSIK` | S-02 · AC-04…10 |
| Teslimat getir | `GET /teslimatlar/{no}` | `200 {teslimatNo, durum, sinif, netKg, birimFiyatlar, deger, gecmis[]}` | `404 TESLIMAT_BULUNAMADI` | çoğu AC |
| Üreticinin teslimatları | `GET /ureticiler/{no}/teslimatlar?tarih=GG` | `200 [teslimat…]` — **tartım zamanına göre artan** (§5) | `404 URETICI_BULUNAMADI` | AC-07 |
| Günlük fiyat gir | `PUT /fiyatlar/{tarih}` `{BIRINCI, IKINCI, UCUNCU}` | `200 {tarih, fiyatlar, gecerlilikBaslangici}` | `422 GECERSIZ_FIYAT` · `422 EKSIK_SINIF_FIYATI` | S-03 · AC-11…13 |
| Günlük fiyat getir | `GET /fiyatlar/{tarih}` | `200 {tarih, fiyatlar}` | `404 FIYAT_BULUNAMADI` | AC-12, 13 |
| Sınıf ver | `POST /teslimatlar/{no}/siniflandirma` `{sinif: BIRINCI│IKINCI│UCUNCU│RET}` | `200 {durum, sinif, deger}` | `409 GECERSIZ_DURUM` · `404 TESLIMAT_BULUNAMADI` · `422 GECERSIZ_SINIF` · `422 ZORUNLU_ALAN_EKSIK` | S-04 · AC-14…16 |
| Tartım düzelt | `POST /teslimatlar/{no}/duzeltme` `{brutKg, daraKg, gerekce}` | `200 {netKg, deger}` | `409 GECERSIZ_DURUM` · `422 GECERSIZ_AGIRLIK` · `422 ZORUNLU_ALAN_EKSIK` | S-07 · AC-26, 27 |
| Avans ver | `POST /ureticiler/{no}/avanslar` `{tutar, istekKimligi}` | `201 {acikAvans}` | `404 URETICI_BULUNAMADI` *(H11: genel 404 kuralının açık yazımı)* · `409 AVANS_SINIRI_ASILDI` · `422 GECERSIZ_TUTAR` · `422 ZORUNLU_ALAN_EKSIK` | S-05 · AC-17…19 |
| Ödeme yap | `POST /teslimatlar/{no}/odeme` `{istekKimligi}` | `201 {odemeNo, deger, kesinti, hakEdis, dusulenAvans, odenecek}` | `409 ZATEN_ODENDI` · `409 GECERSIZ_DURUM` · `409 DEGER_HESAPLANMADI` | S-06 · AC-20…25 |
| Ödemeleri listele | `GET /teslimatlar/{no}/odemeler` | `200 [odeme…]` | `404 TESLIMAT_BULUNAMADI` | AC-23, 25 |
| Stok | `GET /stok` | `200 {BIRINCI:"…", IKINCI:"…", UCUNCU:"…", TOPLAM:"…"}` | — | AC-14, 15, 26 |

**Test kancaları (yalnızca test ortamında açık, taslak):** `POST /_test/sifirla` (bütün veriyi temizler) · `PUT /_test/saat {zaman}` (sunucunun saatini ayarlar). Ürün ortamında kapalı olmalı.

**Sözleşmede eksik kalan ve hocaya / müşteriye sorulacak noktalar:**
1. **Zamanın kontrolü:** AC-08 ve AC-09 "saat 14:00:00'de fiyat değişti" gibi zaman kurgusu istiyor. Kara kutu testi sunucunun saatini nasıl ayarlayacak? Taslakta yalnızca test ortamında açılan `PUT /_test/saat` kancası var; gerçek sözleşmede yoksa bu testler **atlanır** ve not düşülür.
2. **Kimlik ve rol:** Hangi rolün hangi işlemi yapabildiği (M-10) sözleşmede nasıl taşınıyor? (başlık, jeton…) Taslakta yok.
3. **`TESLIMAT_BULUNAMADI`, `FIYAT_BULUNAMADI`:** Kabul kriterlerinde yok, taslağa biz ekledik.
4. **Sınıf adları:** `BIRINCI/IKINCI/UCUNCU` mı, `1/2/3` mü?

---

## 5. Hyrum yasası notları

> "Yeterince çok kullanıcısı olan bir sistemin, söz verilmiş olsun olmasın, dışarıdan görülebilen her davranışına birileri bağımlı hale gelir." (Hyrum Wright; Winters, Manshreck ve Wright 2020)

Bizim için en önemli "kullanıcı" **gizli testler** ve Hafta 10'dan sonra kodu baştan üretebilecek **agent**. Agent bir modülü yeniden ürettiğinde sözleşmede yazılı olmayan her davranış sessizce değişebilir.

Hocanın üç önlemi (H9-S20): (1) önemli davranışı sözleşmeye taşı, (2) önemsiz davranışın değişebileceğini açıkça söyle, (3) mevcut davranışı sabitleyen test yaz.

| Gözlenebilen davranış | Risk | Kararımız | Önlem |
|---|---|---|---|
| **Liste sırası** (üreticinin teslimatları, ödemeler) | Rapor ya da test "ilk eleman sabah teslimatıdır" varsayar; agent sırayı değiştirir | Sözleşmeye yazıldı: **tartım zamanına göre artan**, eşitlikte teslimat no | (1) + regresyon testi T-HY-01 |
| **Sayı biçimi** (para, ağırlık) | `186000` mı `"186000.00"` mı? İstemci sayıyı `float`'a çevirip kuruş kaybeder | Sözleşmeye yazıldı: **metin, sabit basamak** (para 2, ağırlık 1) | (1) + T-HY-02 · ADR-006 |
| **Hata mesajının metni** | İstemci "Bu teslimat zaten ödendi" metnini kontrol eder; yazım düzeltmesi onu bozar | Yalnızca **hata kodu** sözleşmede; mesaj metni değişebilir | (2) Sözleşmede açıkça yazıldı; testler hiçbir zaman mesaja bakmaz |
| **Boş alanın gösterimi** (fiyatı olmayan teslimat) | `null` mı, alan hiç yok mu, `"0.00"` mı? `"0.00"` "değer sıfır" ile karışır | `null` (alan her zaman var) | (1) + T-HY-03 |
| **Teslimat / üretici no biçimi** | İstemci numaraların ardışık arttığını varsayar | Numara **opak** metindir; sırası ve biçimi söz verilmez | (2) |
| **Cevap süresi** | Kantar ekranı 2 sn'lik bir zaman aşımına bağımlı hale gelir | KS-03: tartımların %95'i 2 sn içinde — ölçülür ama sözleşmede garanti değil | (2) + Hafta 12'de ölçüm |
| **TC'nin cevapta görünmesi** | Bir ekran tam TC'yi gösterir; maskeleme gelince bozulur (KVKK) | Hiçbir cevapta TC **dönmez** (Hafta 10 kararı; sorgu TC ile yapılır, cevap üretici no ile döner) | (1) KS-05 |
| **Tekrarlanan isteğin cevabı** | Aynı `istekKimligi` ile ikinci istek 201 mi, 200 mü döner? | İlk isteğin cevabı **aynen** döner | (1) + AC-19 |

**Örnek değerlendirme (Hafta 9 sınav tipi sorusu biçiminde):**
- Teslimat listesi sırası değişti, bir rapor bozuldu → **Hyrum** (sıra söz verilmemişse). Biz sırayı sözleşmeye taşıdık, artık sözleşme ihlali olur.
- `netKg` alanının adı `net_kg` oldu → **Hyrum değil**, sözleşmenin kendisi değişti.
- "zaten ödendi" mesajındaki yazım hatası düzeltildi, bir betik bozuldu → **Hyrum**; betik koda değil mesaja bağımlıydı.

---

## 6. Tasarım kalıpları (ortak sözlük olarak)

Hoca kalıpları kod tekniği olarak değil, **ortak sözlük** olarak istiyor; gereksiz kalıp da gereksiz karmaşıklıktır (H9-S21).

| Kalıp | Projede nerede? | Kullanıyor muyuz? |
|---|---|---|
| **Bağdaştırıcı** | K-02 Kantar, K-03 Banka, K-04 Kalıcılık, K-05 Saat | Evet (ADR-001) |
| **Cephe** | M-07 `ödemeYap`: birçok adımı tek derin işlemin arkasına saklar | Evet (10-moduller §3) |
| **Durum** | DM-1 Teslimat yaşam döngüsü | Fikir olarak evet; kodda **geçiş tablosu** (sözlük) yeterli — durum başına sınıf gereksiz |
| **Depo (Repository)** | Merkezin tanımladığı Depo portu | Evet (ADR-003) |
| **Strateji** | Kesinti / avans kuralları (değişiklik talebinin muhtemel konusu) | **Şimdilik hayır** — tek kural varken gereksiz. Hafta 11'de ikinci kural gelirse eklenir |
| **Gözlemci** | Stok'un teslimat olaylarını dinlemesi | **Hayır** — ADR-007'de reddedildi |
