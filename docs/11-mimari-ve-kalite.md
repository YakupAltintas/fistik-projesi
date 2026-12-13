# Mimari ve Kalite

**Tanım (H8-S7, Booch):** Mimari, "sonradan değiştirmesi pahalı olan temel kararlar"dır: parçalar, nasıl konuştukları ve gerekçeleri.
**Haftanın cümlesi (H8-S2):** "Mimaride 'en iyi' cevap yoktur; yalnızca bilerek seçilmiş ödünleşimler vardır."

---

## 1. Seçilen stil

> **İçi hexagonal (portlar ve bağdaştırıcılar) düzenlenmiş, modüllere ayrılmış bir monolit.**

**Tek cümlelik gerekçe** (H8 çıkış bileti): Tek kişilik bir projede mikroservislerin organizasyonel avantajı yoktur; hexagonal merkez ise para kurallarını kantar, banka ve veritabanından ayırarak onları gerçek dış sistemler olmadan, davranışla test etmemizi sağlar.

- Hocanın önerisiyle aynı (H8-S23): "İki kişilik bir grup için içi hexagonal düzenlenmiş, iyi modüllere ayrılmış bir monolit önerilir."
- Karar ve reddedilen seçenekler Hafta 9'da **ADR-001** olarak yazılacak.

---

## 2. Hexagonal yapı (H8-S10/S11, Cockburn 2005)

- **Merkez:** İş kuralları (Hafta 7'deki M-01 … M-12). Dış dünya hakkında hiçbir şey bilmez.
- **Port:** Merkezin dış dünyadan ne beklediğini söyleyen arayüz. Merkez tanımlar.
- **Bağdaştırıcı:** O portu belirli bir dış sistemle gerçekleştiren kod.
- **Bağımlılık yönü:** Her zaman dışarıdan içeriye. Merkez hiçbir bağdaştırıcıya bağımlı değildir.

```mermaid
flowchart LR
    subgraph GIRIS["Giriş bağdaştırıcıları"]
        API["K-01 API<br/>(arayüz sözleşmesi)"]
        TEST["Kabul testleri<br/>(gizli testler dahil)"]
    end

    subgraph MERKEZ["MERKEZ — iş kuralları"]
        direction TB
        UC["Kullanım durumları<br/>tart · sınıfVer · fiyatlarıGir<br/>avansVer · ödemeYap · rapor"]
        DOM["Modüller M-01 … M-12<br/>Teslimat · Fiyat Defteri · Hak Ediş<br/>Avans · Ödeme · Stok · Takvim …"]
        P1(["Kantar portu"])
        P2(["Banka portu"])
        P3(["Depo portu"])
        P4(["Saat portu"])
        UC --> DOM
    end

    subgraph CIKIS["Çıkış bağdaştırıcıları (gerçek / sahte)"]
        KAN["K-02 Kantar<br/>gerçek · sahte: sabit ağırlık"]
        BNK["K-03 Banka<br/>gerçek · sahte: hep onay / hep ret"]
        DB["K-04 Kalıcılık<br/>veritabanı · sahte: bellek içi"]
        SAAT["K-05 Saat<br/>sistem saati · sahte: elle ayarlanan"]
    end

    API --> UC
    TEST --> API
    P1 -.-> KAN
    P2 -.-> BNK
    P3 -.-> DB
    P4 -.-> SAAT
```

### Portlar

| Port | Yön | Merkezin beklediği | Gerçek bağdaştırıcı | Sahte bağdaştırıcı (test) | Belirsizlik |
|---|---|---|---|---|---|
| Kullanım durumları | Giriş | Dış dünyanın merkeze yaptırabileceği işlemler | K-01 API (arayüz sözleşmesine harfiyen uyar) | Doğrudan çağıran birim testleri | Sözleşme belgesi yok |
| Kantar | Çıkış | "Şu anki ağırlığı ver" | Kantar cihazı sürücüsü ya da elle giriş ekranı | Sabit ağırlık döndüren kantar | B-06 |
| Banka | Çıkış | "Bu üreticiye bu tutarı gönder" | Banka servisi | Her zaman "onay" / her zaman "ret" | B-23 (V-13'e göre şimdilik kullanılmıyor) |
| Depo (kalıcılık) | Çıkış | "Teslimatı/avansı/üreticiyi kaydet ve getir"; ödeme için **bölünmez işlem** | Veritabanı | Bellek içi depo | — |
| Saat | Çıkış | "Şu an ne?" | Sistem saati (Türkiye saati) | Elle ayarlanan saat | B-16, AC-09 |

> Hocanın notu (H8-S11): Sahte bağdaştırıcılar "koda bakmadan, davranışla doğrulamanın en temiz yolu"dur. Agent'a da "yalnızca bu bağdaştırıcıyı yaz, merkeze dokunma" denebilir.

### Sınır kuralları (agent'a verilecek bağlamın parçası)

1. **API'de iş kuralı yok.** API yalnızca isteği çevirir, kullanım durumunu çağırır, sonucu sözleşmedeki biçime çevirir (H8-S9 katman kuralı).
2. **Merkez dış kütüphaneye bağımlı değil:** veritabanı, web çatısı, kantar sürücüsü merkezde görünmez.
3. **Merkez saati kendisi okumaz,** Saat portundan sorar (sınır testleri için).
4. **Para hesapları yalnızca M-05 ve M-12'de** yapılır; API ya da raporlar yeniden hesaplamaz.
5. **Bölünmez işlem:** Ödeme (S-06) Depo portunun tek bir işlemi (transaction) içinde yapılır.

---

## 3. Stillerin karşılaştırması (H8-S9 … S14, S22/S23)

Bizim bağlamımız: tek kişi, tek firma, hasat yoğunluğunda günde yüzlerce teslimat (taslak, B-35), para hesaplayan bir sistem.

| Ölçüt | Katmanlı | Hexagonal monolit | Olay güdümlü | Mikroservis |
|---|---|---|---|---|
| **İşlevsel uygunluk** (para doğruluğu test edilebilir mi?) | Orta: iş kuralları veri katmanına bağımlı | **Yüksek:** kurallar sahte bağdaştırıcılarla tek başına test edilir | Orta: "bu olaydan sonra ne oldu?" tek yerde yazılı değil | Orta: kurallar servislere dağılır |
| **Güvenilirlik** (çift ödeme olmaması) | Yüksek: tek veritabanı işlemi | **Yüksek:** tek veritabanı işlemi | Düşük: olaylar arası tutarlılık zor | Düşük: servisler arası işlem gerekir |
| **Bakım yapılabilirlik** (kural değişikliği) | Orta | **Yüksek:** kurallar merkezde, modüllerde | Yüksek: yeni tepki eklemek kolay | Yüksek, ama sözleşme yönetimi gerekir |
| **Performans** (günde yüzlerce teslimat) | Yeterli | **Yeterli** | Yeterli | Gereksiz ölçek |
| **İşletim yükü** (tek kişi) | Düşük | **Düşük:** tek program | Orta: kuyruk ve izleme | **Yüksek:** çok servis, ağ hataları |

**Sonuç:** Hexagonal monolit. Olay güdümlü yapı yalnızca yerel bir tepki için (ör. "teslimat sınıflandırıldı" olayını Stok'un dinlemesi) düşünülebilir; Hafta 9'da ADR'ye yazılacak.
Mikroservisin asıl avantajı organizasyoneldir (Conway, H8-S23 NOT); tek kişilik projede yoktur. "Üretmesi kolay" ile "işletmesi kolay" farklı şeylerdir (H8-S28 NOT).

---

## 4. Kalite nitelikleri (ISO/IEC 25010)

Hocanın notu (H8-S19): "Agent'lar kalite niteliklerini siz yazmazsanız atlar." Vizede ezber beklenmiyor; gereksinimi doğru niteliğe eşlemek yeterli (H8-S20 NOT).

| ISO/IEC 25010 niteliği | Bu projede ne demek? | Kalite senaryosu |
|---|---|---|
| **İşlevsel uygunluk** | Ödeme, kesinti ve avans hesabı kuruşu kuruşuna doğru | KS-01 |
| Performans verimliliği | Hasat yoğunluğunda kantarda kuyruk oluşmaması | KS-03 |
| Uyumluluk (birlikte çalışma) | Kantar ve (varsa) banka ile konuşabilmek; arayüz sözleşmesine uymak | K-01, K-02 |
| Kullanılabilirlik | Mevsimlik kantar görevlisinin yardım almadan çalışabilmesi | KS-08 |
| **Güvenilirlik** | Çift ödeme olmaması; kesintide tartımın kaybolmaması | KS-02, KS-04 |
| **Güvenlik** | Rol yetkileri; TC kimlik no, IBAN ve telefonun korunması (KVKK); düzeltmelerin izi | KS-05, KS-06 |
| Bakım yapılabilirlik | Kesinti, avans ve fiyat kurallarının tek modülde değişmesi | KS-07 |
| Taşınabilirlik | Farklı bilgisayarlarda kurulabilmesi | — (önemsiz) |

### En önemli üç nitelik (H8 ödevi; müşteri saati 5'te doğrulanacak)

1. **İşlevsel uygunluk:** Sistem para hesaplıyor. Yanlış hesap hem üreticiye hem firmaya doğrudan zarar verir ve fark edilmeyebilir ("testler yeşil, sistem yanlış", H1-S30).
2. **Güvenilirlik:** Çift ödeme geri alınması zor bir para kaybıdır; kantar hasatta durursa üretici kuyrukta bekler.
3. **Güvenlik:** Sistem kişisel ve finansal veri tutuyor (KVKK); ödemeyi ve tartımı yetkisiz birinin değiştirebilmesi doğrudan para kaybıdır.

---

## 5. Kalite senaryosundan mimari karara (H8-S24)

Hocanın zinciri: **senaryo → mimari karar → yeni risk → yeni senaryo**. "Her mimari karar bir kalite senaryosuna cevaptır ve her biri yeni bir ödünleşim getirir." Bu zincirler Hafta 9'da ADR'ye dönüşecek.

### Zincir 1: Çift ödeme (KS-02)

| Adım | İçerik |
|---|---|
| Senaryo | Aynı teslimat için iki ödeme isteği aynı anda gelir → yalnızca biri işlenmeli (%100) |
| Mimari karar | Ödeme tek bir derin işlemde (M-07) ve **tek bir veritabanı işlemi** içinde yapılır; teslimat başına tek ödeme kaydına izin veren **benzersizlik kısıtı**; aynı istek kimliğiyle gelen tekrar istek ilk sonucu döner |
| Yeni risk | Kilit ya da işlem çakışması yoğunlukta isteklerin beklemesine yol açabilir (performansla ödünleşim) |
| Yeni senaryo | Yoğun günde ödeme onaylarının %95'i 2 saniyede tamamlanır; çakışan istek "zaten ödendi" ile hemen döner, beklemez |

### Zincir 2: Kantarda bağlantı kesintisi (KS-04, B-36 AÇIK)

| Adım | İçerik |
|---|---|
| Senaryo | Kantarda internet/sunucu bağlantısı koparsa tartım durmamalı |
| Mimari karar (seçenek A) | Kantarda yerel bir kayıt tutulur; bağlantı gelince sunucuyla eşitlenir |
| Yeni risk | Bağlantı yokken fiyat güncel olmayabilir (V-01 fiyat dondurma bozulur); aynı tartım iki kez gönderilebilir (çift teslimat) |
| Yeni senaryo | Bağlantı geldikten sonra 1 dakika içinde eşitleme; her yerel tartımın benzersiz kimliği olduğundan tekrar gönderim yeni teslimat oluşturmaz; çevrimdışı tartımlar fiyatı sunucuda alır |
| Seçenek B | Bağlantı yoksa tartım reddedilir, kâğıt makbuza geçilir → mimari basit kalır, risk kullanılabilirliğe kayar |

> Hangi seçeneğin seçileceği **müşterinin kararıdır** (B-36). Seçenek A mimariyi belirgin biçimde karmaşıklaştırır; hocanın spiral modeli notu (H8-S28): "En riskli kalite niteliği mimarinin ilk sınanacak yeri olmalıdır."

### Zincir 3: Kural değişikliği (KS-07)

| Adım | İçerik |
|---|---|
| Senaryo | Müşteri kesinti oranını ya da avans kuralını değiştirir → değişiklik tek modüle dokunur, eski testler geçmeye devam eder |
| Mimari karar | Kurallar merkezde, kendi modüllerinde (M-05, M-06); oranlar kodun içine dağılmaz, tek yerde tanımlıdır |
| Yeni risk | Kural değişikliği geçmiş teslimatların hesabını da değiştirebilir (ödenmiş teslimatlar yeniden hesaplanırsa INV-08 bozulur) |
| Yeni senaryo | Kural değişikliği yalnızca **değişiklikten sonraki** ödemelere uygulanır; ödenmiş teslimatların dökümü değişmez. "Mevcut kayıtlara ne olacak?" müşteriye sorulur |

### Zincir 4: Para doğruluğu (KS-01)

| Adım | İçerik |
|---|---|
| Senaryo | Ödemelerin %100'ü kuruşu kuruşuna doğru |
| Mimari karar | Para için ondalık tip (M-12), `float` yasak; hesap yalnızca M-05'te; raporlar hesabı tekrar yapmaz, kayıtlı dökümü okur |
| Yeni risk | Ödeme dökümü kaydedildiği için hesap kuralı değişince eski dökümler ile yeni formül farklı sonuç verebilir |
| Yeni senaryo | Zincir 3 ile aynı: dökümler kayıtlı kalır ve hangi kural sürümüyle hesaplandığı görülür |

---

## 6. Ödünleşimler (yazılı olmazsa "kimse bir seçim yapıldığını bile bilmez", H8-S21)

| No | Kazanılan | Kaybedilen | Gerekçe | ADR adayı |
|---|---|---|---|---|
| Ö-1 | Güvenilirlik (çift ödeme yok) | Performans (kilit beklemesi) | Para kaybı, birkaç saniyelik beklemeden çok daha pahalı | ADR: Ödemenin bölünmezliği |
| Ö-2 | Bakım ve test edilebilirlik (hexagonal) | Başlangıç hızı (portlar ve sahte bağdaştırıcılar ek kod) | Değişiklik talebi (H11) ve gizli testler için yapının değişime dayanması gerekiyor | ADR-001 |
| Ö-3 | Basit işletim (monolit) | Bir parça çökerse bütün sistem durur | Tek kişi, tek firma; mikroservis işletimi taşınamaz | ADR-001 |
| Ö-4 | Fiyat tutarlılığı (tartımda dondurma) | Esneklik (gün içi fiyat düşüşü/artışı eski teslimata yansımaz) | V-01 varsayımı; B-02 müşteri kararı bekliyor | ADR: Fiyatın geçerli olduğu an |
| Ö-5 | Kullanılabilirlik (çevrimdışı kantar) | Basitlik ve tutarlılık | B-36 cevaplanmadan karar verilmeyecek | ADR: Kesinti politikası |
| Ö-6 | Hesap verebilirlik (düzeltme izi, kayıtlı dökümler) | Depolama ve karmaşıklık | Para sisteminde "kim, neyi, ne zaman değiştirdi?" sorusunun cevabı şart | ADR: Düzeltme ve iz kaydı |

---

## 7. İlk sınanacak yer (spiral, H8-S28 NOT)

Geliştirme Hafta 10'da başladığında ilk dikey dilim **en riskli niteliği** sınayacak:

> **Tart → sınıf ver → öde** akışı, avans mahsubu ve çift ödeme denemesiyle birlikte (AC-04, AC-14, AC-20, AC-21, AC-25).

Gerekçe: İşlevsel uygunluk ve güvenilirlik en önemli iki nitelik; ikisi de bu akışta sınanıyor. Raporlama ve kullanılabilirlik sonraya kalabilir.

---

## 8. Teknoloji seçimi

> **Karar verildi (Hafta 9):** Python + FastAPI — bkz. [ADR-002](adr/ADR-002-teknoloji.md). Aşağıdaki tablo kararın girdisi olarak korunuyor.

Slaytlar dil dayatmıyor (H6 NOT: "Gösterim bilerek dilden bağımsız tutuldu"). Seçim Hafta 9'da bir ADR olacak. Ölçütler: arayüz sözleşmesinin biçimi (belge yok), ondalık para tipi, bölünmez veritabanı işlemi, özellik tabanlı ve mutasyon testi araçları.

| Seçenek | Artı | Eksi |
|---|---|---|
| Java + Spring Boot | Okuma materyali (okuma_5) doğrudan kaynak; `BigDecimal`, `@Transactional`; JUnit, jqwik (özellik testi), PIT (mutasyon) | Daha çok kod |
| Python + FastAPI | Daha az kod; `Decimal`, `Enum`; pytest, Hypothesis (slaytta adı geçiyor), mutmut | Tip denetimi daha zayıf (mypy ile güçlendirilebilir) |
