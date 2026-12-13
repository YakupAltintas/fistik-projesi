# ADR-004: Ödemenin bölünmezliği ve çift ödemenin engellenmesi

**Durum:** Kabul edildi · 2026-12-07

## Bağlam
- Ödeme (S-06) üç şeyi birlikte değiştirir: ödeme kaydı, üreticinin açık avansı, teslimatın durumu. Biri olup diğeri olmazsa para kaybolur ya da çift sayılır.
- İki muhasebeci aynı teslimatı aynı anda ödeyebilir; oku-kontrol et-yaz adımları 20 farklı sırayla karışabilir ve bazılarında iki ödeme kaydı oluşur ([09-sozlesmeler-degismezler.md](../09-sozlesmeler-degismezler.md)).
- Ağ tekrarı ya da çift tıklama aynı isteği iki kez gönderebilir (AC-19).
- İlgili değişmezler: INV-01, INV-02, INV-04, INV-05. Kalite senaryosu: KS-02.
- Hocanın uyarısı: eşzamanlılık hataları demoda görünmez (H5-S12).

## Seçenekler
1. Tek veritabanı işlemi + teslimat başına tek ödeme kaydına izin veren **benzersizlik kısıtı** + **istek kimliği** (aynı kimlikle gelen tekrar istek ilk sonucu döner)
2. Uygulama içinde bir kilit (mutex) ile ödemeleri sıraya koymak
3. İyimser kilit: teslimata sürüm numarası; yazarken sürüm değişmişse işlemi reddet
4. Önlem almamak (agent'ın varsayılan davranışı)

## Karar
**Seçenek 1.** `ödemeYap` (M-07) tek bir derin işlemdir; bütün adımlar tek veritabanı işlemi içinde yapılır. Çift ödemenin son savunması veritabanındaki benzersizlik kısıtıdır.

## Gerekçe
- **Seçenek 2 reddedildi:** Yalnızca tek program örneğinde çalışır; iki örnek çalışırsa koruma kaybolur. Veritabanı düzeyinde bir garanti yoktur.
- **Seçenek 3 reddedildi:** Doğru çalışır ama bütün okuma/yazma yollarında sürüm denetimini doğru kurmak gerekir; hata yapılabilecek yer sayısı artar. Benzersizlik kısıtı aynı korumayı tek yerde verir.
- **Seçenek 4 reddedildi:** INV-02'yi ihlal eder; çift ödeme doğrudan para kaybıdır.

## Sonuçlar
- **Olumlu:** Çift ödeme veritabanı düzeyinde imkânsızdır; ödeme ya tamamen olur ya hiç olmaz; tekrar istekler güvenlidir.
- **Olumsuz:** Ödeme sırasında yazma kilidi diğer yazmaları kısa süre bekletir (KS-03 ile ödünleşim; ADR-003'teki SQLite sınırlamasıyla birleşir). İstemcinin her ödeme isteğinde bir istek kimliği göndermesi gerekir; arayüz sözleşmesinde böyle bir alan yoksa bu karar gözden geçirilecek. Eşzamanlılık testleri (AC-25, T-DM1-24) gerçek veritabanıyla da koşmalıdır; bellek içi sahte depo bunu tek başına kanıtlamaz.
