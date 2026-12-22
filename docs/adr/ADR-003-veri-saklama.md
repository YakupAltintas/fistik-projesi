# ADR-003: Verinin saklanması — SQLite, depo portunun arkasında

**Durum:** Kabul edildi · 2026-12-07

## Bağlam
- **Ekip / süre:** Tek kişi, ~6 hafta; kurulum ve işletim yükü düşük olmalı.
- **Yük:** Günde yaklaşık 300 teslimat (taslak); yazma işlemleri az, ama ödeme ve avans **bölünmez işlem** gerektiriyor (ADR-004).
- Gizli testler sistemi çalıştırıp dışarıdan sınayacak; kurulumun basit olması önemli.
- Veri kişisel bilgi içeriyor (TC kimlik no, telefon) — KVKK.

## Seçenekler
1. SQLite (tek dosya, ilişkisel, işlem desteği)
2. PostgreSQL (sunucu tabanlı ilişkisel veritabanı)
3. JSON dosyaları / bellek içi saklama
4. Belge veritabanı (ör. MongoDB)

## Karar
**Seçenek 1: SQLite**, merkezin tanımladığı **Depo portu** (K-04) arkasında. Testlerde aynı port bellek içi sahte depoyla da gerçekleştirilecek.

## Gerekçe
- **Seçenek 2 reddedildi:** Eşzamanlı yazmada daha güçlü, ama ayrı bir sunucu kurmak ve işletmek gerekir; bu yükte gereksiz.
- **Seçenek 3 reddedildi:** Bölünmez işlem ve benzersizlik kısıtı yoktur; çift ödemeyi (INV-02) ve avans korunumunu (INV-05) uygulama koduyla korumak gerekir; program çökünce veri kaybı riski var.
- **Seçenek 4 reddedildi:** Veriler (üretici–teslimat–ödeme–avans) ilişkisel; benzersizlik ve çok tablolu işlem için ilişkisel model daha uygun.
- **Seçenek 1:** Kurulum yok, tek dosya; işlem (transaction) ve benzersizlik kısıtı destekler; Python ile birlikte gelir.

## Sonuçlar
- **Olumlu:** Kurulum gerektirmez; ödeme için tek işlem ve benzersizlik kısıtı veritabanı düzeyinde sağlanır.
- **Olumsuz:** SQLite aynı anda tek yazara izin verir; yoğunlukta yazma istekleri sıraya girer (KS-03 ile ödünleşim; bu yükte kabul edilebilir, ölçülecek). Daha büyük yükte PostgreSQL'e geçmek gerekirse yalnızca K-04 bağdaştırıcısı değişir (ADR-001 sayesinde). Veritabanı dosyası kişisel veri içerdiği için dosya erişimi korunmalı ve depoya (git) eklenmemelidir.
