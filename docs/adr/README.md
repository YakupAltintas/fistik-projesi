# Mimari Karar Kayıtları (ADR)

Biçim: Nygard — Başlık · Durum · Bağlam · Seçenekler · Karar · Gerekçe (her reddedilen seçenek için) · Sonuçlar (olumlu **ve** olumsuz).

**Kurallar:**
- Kabul edilmiş bir ADR silinmez ve içeriği değiştirilmez; karar değişirse yeni ADR yazılır, eskisinin durumu "Yerini ADR-0xx aldı" olur.
- Gerekçeyi proje sahibi yazar ve onaylar; AI yalnızca taslak önerir (H9-S14).
- Müşteri kararına bağlı ADR'ler "Önerildi" durumunda kalır.

| No | Başlık | Durum | İlgili |
|---|---|---|---|
| [ADR-001](ADR-001-mimari-stil.md) | Mimari stil: içi hexagonal modüler monolit | Kabul edildi | 11-mimari, KS-01/02/07 |
| [ADR-002](ADR-002-teknoloji.md) | Dil ve çatı: Python + FastAPI | Kabul edildi | ADR-004, 006 |
| [ADR-003](ADR-003-veri-saklama.md) | Veri saklama: SQLite, Depo portu arkasında | Kabul edildi | K-04, INV-02/05 |
| [ADR-004](ADR-004-odemenin-bolunmezligi.md) | Ödemenin bölünmezliği, çift ödeme | Kabul edildi | S-06, INV-01/02/04/05, KS-02 |
| [ADR-005](ADR-005-fiyatin-gecerli-oldugu-an.md) | Fiyatın geçerli olduğu an | **Önerildi** (B-02/12/15) | V-01, INV-09 |
| [ADR-006](ADR-006-para-ve-yuvarlama.md) | Para ve yuvarlama | Kabul edildi (B-37 bekliyor) | M-12, KS-01, AC-22 |
| [ADR-007](ADR-007-stok-guncellemesi.md) | Stokun güncellenme yolu | Kabul edildi (ADR-009 genişletti) | INV-07, V-17 |
| [ADR-008](ADR-008-taslak-sozlesmeyle-gelistirme.md) | Gerçek sözleşme gelmeden taslak sözleşmeyle geliştirme | Kabul edildi (sözleşme gelince gözden geçirilecek) | K-01, 12 §4 |
| [ADR-009](ADR-009-satis-ve-stok-cikisi.md) | Satış ve stok çıkışı | Kabul edildi (B-31 onayı bekliyor) | INV-07/12, V-20 |

**Yazılması beklenenler:** kantar kesintisi politikası (B-36, KS-04 — müşteri cevabından sonra), Hafta 11 değişiklik talebi ADR'si.
