# ADR-008: Gerçek arayüz sözleşmesi gelmeden taslak sözleşmeyle geliştirmeye başlamak

**Durum:** Kabul edildi · 2026-12-07

## Bağlam
- Hafta 10'da geliştirme başlıyor (H10-S27). Hocanın arayüz sözleşmesi ve problem tanımı belgesi elimizde değil.
- Gizli kabul testleri (%30) o sözleşme üzerinden çalışacak. Sözleşme biçimi yanlışsa iş kuralları doğru olsa bile testler geçmez.
- **Süre:** Geliştirme için ~6 hafta var; Hafta 11'de içeriği bilinmeyen bir değişiklik talebi gelecek.
- Mimari (ADR-001) sözleşmenin biçimini yalnızca K-01 API bağdaştırıcısında saklıyor; test paketi de biçimi yalnızca `surucu.py`'de saklıyor.

## Seçenekler
1. Sözleşme gelene kadar ürün kodu yazmamak
2. Taslak sözleşmeyle ([12](../12-c4-ve-arayuz.md) §4) geliştirmeye başlamak; gerçek sözleşme gelince K-01 ve sürücüyü değiştirmek
3. Sözleşmeyi hiç düşünmeden, iş kurallarını doğrudan bir kullanıcı arayüzüyle geliştirmek

## Karar
**Seçenek 2.**

## Gerekçe
- **Seçenek 1 reddedildi:** Hafta 10–11'deki geliştirme ve değişiklik talebi süresi boşa gider; iş kurallarının (para, durum makinesi) doğruluğunu kanıtlamaya hiç başlanamaz. Bu kurallar sözleşme biçiminden bağımsızdır.
- **Seçenek 3 reddedildi:** Gizli testler kullanıcı arayüzünü değil sözleşmeyi kullanır; kurallar arayüze gömülürse sözleşme gelince taşınmaları gerekir.
- **Seçenek 2:** İş kuralları merkezde, sözleşme biçimi tek bir bağdaştırıcıda. Biçim yanlış çıkarsa değişikliğin adresi bellidir (bilgi gizleme, H7).

## Sonuçlar
- **Olumlu:** Kurallar şimdiden kara kutu testleriyle doğrulanır; değişiklik talebi gelince çalışan bir sistem ve regresyon paketi hazır olur.
- **Olumsuz:** Gerçek sözleşme taslaktan çok farklıysa K-01 ve `surucu.py` yeniden yazılır. Taslakta olup sözleşmede olmayan davranışlar (ör. test kancaları, hata kodlarının adları) **çöpe gidebilir**. Sözleşme gelene kadar gizli testlerin geçeceğine dair hiçbir kanıt yoktur.
- **Gözden geçirme koşulu:** Hocanın sözleşmesi geldiği gün bu kayıt yeniden değerlendirilir; farklar bir değişiklik günlüğüne yazılır.
