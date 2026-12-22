# ADR-002: Programlama dili ve çatı — Python + FastAPI

**Durum:** Kabul edildi · 2026-12-07 · Karar veren: proje sahibi

## Bağlam
- **Ekip / süre:** Tek kişi, ~6 hafta geliştirme; sözlü savunmada kodu ve kararları tek başıma açıklamam gerekecek.
- Dış dünyaya bir **arayüz sözleşmesi** üzerinden hizmet verilecek; sözleşme belgesi henüz elimizde değil, büyük olasılıkla HTTP/JSON biçiminde (H9-S17 örneği).
- Gerekenler: ondalık para tipi (ADR-006), bölünmez veritabanı işlemi (ADR-004), durum alanı için enum (DM-1), özellik tabanlı test ve mutasyon testi araçları (H11).
- Slaytlar dil dayatmıyor (H6 NOT).

## Seçenekler
1. Python + FastAPI
2. Java + Spring Boot
3. TypeScript + Node.js (Express/NestJS)

## Karar
**Seçenek 1:** Python 3.11+, FastAPI, pytest, Hypothesis (özellik tabanlı test), mutmut (mutasyon testi).

## Gerekçe
- **Seçenek 2 reddedildi:** Güçlü tip denetimi ve okuma materyali (okuma_5) avantajdı; ancak aynı iş için daha çok kod demek ve tek kişilik ~6 haftalık süreye göre ağır.
- **Seçenek 3 reddedildi:** Para için yerleşik ondalık tip yok (ek kütüphane gerekir); test araçları için ders kaynaklarında bir dayanak yok.
- **Seçenek 1:** `Decimal` ve `Enum` dilin içinde; FastAPI istek/cevap şemalarını tiplerle tanımlar ve otomatik OpenAPI belgesi üretir (arayüz sözleşmesine uyumu denetlemeyi kolaylaştırır); Hypothesis slaytlarda adı geçen araçtır (H11).
- **Proje sahibinin gerekçesi:** Projeyi tek başıma yapıyorum ve sözlü savunmada agent'ın yazdığı kod dahil her satırı açıklamam gerekecek. Bu yüzden en kısa ve en okunur kodu üreten dili seçtim: bir para kuralını Python'da birkaç satırda okuyup "bu satır kesintiyi hesaplıyor" diyebiliyorum, Java'da aynı kural sınıflar ve yapılandırma arasına dağılırdı. İkinci neden zaman: tek kişiyle, kısıtlı sürede spesifikasyon, test paketi, hat ve ürünü birlikte yetiştirmem gerekiyordu; Python'da test yazmak (pytest, Hypothesis) ürün yazmak kadar hızlı. Bu kararın bedelini de biliyorum: tip hataları derleme anında değil çalışma anında çıkar, o yüzden güvencemi testlere ve mutasyon analizine dayandırdım.
- *Not (Hafta 11):* mutmut Windows'ta çalışmadığı için mutasyon testi kendi betiğimizle yapıldı (`scripts/mutasyon.py`, [16](../16-gelistirme-gunlugu.md) §7.2). Karar değişmedi, yalnızca araç değişti.

## Sonuçlar
- **Olumlu:** Az kod; para ve durum tipleri dilin içinde; test araçları ders içeriğiyle aynı.
- **Olumsuz:** Tip denetimi çalışma zamanındadır; tip hatalarını yakalamak için `mypy` CI hattına eklenmelidir (Hafta 12). Agent'ın uydurma paket önermesine (slopsquatting, H15) karşı her yeni bağımlılık elle doğrulanmalıdır.
