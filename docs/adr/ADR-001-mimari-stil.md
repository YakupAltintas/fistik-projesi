# ADR-001: Mimari stil — içi hexagonal modüler monolit

**Durum:** Kabul edildi · 2026-12-07

## Bağlam
- **Ekip:** Tek kişi. Kod üretiminde agent kullanılacak; doğrulamayı ben yapacağım.
- **Yük:** Tek firma; hasat yoğunluğunda günde yaklaşık 300 teslimat (taslak, B-35 AÇIK).
- **Süre:** Geliştirme Hafta 10–15, yaklaşık 6 hafta. Hafta 11'de içeriği bilinmeyen bir değişiklik talebi gelecek.
- Sistem para hesaplıyor; en önemli nitelikler işlevsel uygunluk ve güvenilirlik (KS-01, KS-02).
- Gizli kabul testleri arayüz sözleşmesi üzerinden, kodu görmeden çalışacak.

## Seçenekler
1. İçi hexagonal (portlar ve bağdaştırıcılar) modüler monolit
2. Klasik katmanlı monolit (ekran → iş kuralları → veri erişimi)
3. Mikroservisler ve olaylar (teslimat, ödeme, stok ayrı servisler)
4. Modülsüz tek program

## Karar
**Seçenek 1.** İş kuralları merkezde, Hafta 7'deki modüllere (M-01 … M-12) ayrılmış; kantar, banka, veritabanı ve saat portların arkasında.

## Gerekçe
- **Seçenek 2 reddedildi:** İş kuralları veri katmanına bağımlı kalır; para kurallarını veritabanı olmadan test etmek zorlaşır.
- **Seçenek 3 reddedildi:** Mikroservisin asıl avantajı organizasyoneldir (Conway, H8-S23); tek kişilik projede yoktur. Ödeme ve avans gibi işlemler servisler arasında bölünür, çift ödemeyi engellemek zorlaşır, işletim yükü artar.
- **Seçenek 4 reddedildi:** Değişiklik talebi gelince değişikliğin "tek adresi" olmaz (Hafta 7 karşılaştırması: 20'ye karşı 11 modül).
- **Seçenek 1:** Sahte bağdaştırıcılarla kurallar davranışla test edilir; tek veritabanı işlemiyle bölünmez ödeme kolaydır; hocanın önerisiyle uyumludur (H8-S23).

## Sonuçlar
- **Olumlu:** Kurallar dış sistemlerden bağımsız test edilir. Değişiklikler çoğunlukla tek modülde kalır. Tek programı kurmak ve izlemek kolaydır.
- **Olumsuz:** Program çökerse bütün sistem durur (kantar dahil); bu risk KS-04 ve ileride yazılacak kesinti politikası ADR'siyle birlikte ele alınacak. Portlar ve sahte bağdaştırıcılar başlangıçta ek kod demektir. Modül sınırlarını dil zorlamaz; disiplinle (ve ileride bir bağımlılık denetimiyle) korunmalıdır.
