# Durum Makineleri

**Tanım (H6-S7):** "Durum, sistemin geçmişte olanlardan hatırladığı ve bir sonraki olaya nasıl tepki vereceğini belirleyen bilgidir." Sonucu olay tek başına değil, **olay ile durum birlikte** belirler.

**Gösterim (H6-S8/S9, Harel 1987):** Siyah nokta başlangıçtır; son durumların çıkışı yoktur; olaylar oklarda, koşullar **[köşeli parantez]** içindedir. Okuma kalıbı: "X durumundayken Y olursa Z'ye geçer."

**Geçiş tablosu (H6-S10):** Satırlar durum, sütunlar olay. Her hücre üç şeyden biridir:

| Hücre | Anlamı |
|---|---|
| Durum adı | Karar verilmiş geçiş |
| **—** | Bilinçli olarak yok sayılır: işlem reddedilir, **durum değişmez** (bu da bir karardır) |
| **?** | Kimse karar vermemiş → **müşteri sorusu**. "Sorulmazsa agent sessizce doldurur." |

> Hocanın uyarısı (H6-S14 NOT): Agent'ın "?" hücrelerini kendi doldurmasını tamamen engelleyemezsiniz, "bu yüzden tabloyu siz doldurmalısınız."

Değerler çalışma varsayımlarına dayanır: [00-calisma-varsayimlari.md](00-calisma-varsayimlari.md).

---

## Bütün proje: dört makine ve aralarındaki bağlar

Projede durumu olan dört şey var. Aşağıdaki çizim hepsini birlikte gösterir; ayrıntılar her makinenin kendi bölümündedir. DM-1'in iç kutuları **alt durumdur** (fiyat belli mi?); 28 hücrelik geçiş tablosunu değiştirmez.

```mermaid
stateDiagram-v2
    state "DM-1 Teslimat" as T {
        [*] --> FiyatBekliyor : tart [o gün fiyat yok]
        [*] --> FiyatiSabit : tart [fiyat var]
        state "Tartıldı" as Tartildi {
            state "Fiyat bekliyor" as FiyatBekliyor
            state "Fiyatı sabit" as FiyatiSabit
            FiyatBekliyor --> FiyatiSabit : fiyat bağla
        }
        state "Sınıflandırıldı" as Siniflandirildi {
            state "Değeri yok" as DegeriYok
            state "Değeri belli" as DegeriBelli
            DegeriYok --> DegeriBelli : fiyat bağla
        }
        FiyatBekliyor --> DegeriYok : sınıf ver
        FiyatiSabit --> DegeriBelli : sınıf ver
        Tartildi --> Tartildi : tartımı düzelt [gerekçe var]
        Siniflandirildi --> Siniflandirildi : tartımı düzelt [gerekçe var]
        Tartildi --> Reddedildi : ret ver
        DegeriBelli --> Odendi : öde
        Reddedildi --> [*]
        Odendi --> [*]
    }
```

| Tetikleyen | Tetiklenen | Nerede? |
|---|---|---|
| DM-4 "fiyat gir" | DM-1 "fiyat bağla" (o günün fiyat bekleyen teslimatları) | `FistikSistemi.fiyat_gir`, tek iş birimi |
| DM-1 "öde" | DM-2 "mahsup et" (üreticinin açık avansları) | `odeme.odeme_yap`, tek iş birimi (ADR-004) |

**Makinesi olmayanlar:** Üretici ve Alıcı (kayıttan sonra tek durum), Ödeme (tek adım; teslimatın son durumu), Satış (tek adım; kaydedilince kesindir, V-20), Stok (durum değil miktar).

---

## DM-1 Teslimat

Ödeme bir teslimatın yaşam döngüsünün son adımı olduğu için (V-13: tek seferde ödeme) ayrı bir ödeme makinesi çizilmedi.

```mermaid
stateDiagram-v2
    [*] --> Tartildi : tart [üretici kayıtlı, brüt > dara]

    Tartildi --> Tartildi : fiyat bağla [fiyat yok]
    Tartildi --> Tartildi : tartımı düzelt [gerekçe var]
    Tartildi --> Siniflandirildi : sınıf ver (1/2/3)
    Tartildi --> Reddedildi : ret ver

    Siniflandirildi --> Siniflandirildi : fiyat bağla [değer yok] / değeri hesapla
    Siniflandirildi --> Siniflandirildi : tartımı düzelt [gerekçe var] / değer ve stoku yeniden hesapla
    Siniflandirildi --> Odendi : öde [değer hesaplandı]

    Reddedildi --> [*]
    Odendi --> [*]

    note right of Reddedildi
        Son durum mu?
        İtiraz ve iade: ? (B-07, B-39)
    end note
    note right of Odendi
        Ödeme düzeltmesi: ? (B-26)
    end note
```

### Durumlar

| Durum | Anlamı | Değeri var mı? | Stokta mı? |
|---|---|---|---|
| **Tartıldı** | Net ağırlık belli, kalite bekleniyor. Fiyat tartım anında dondurulmuş ya da (fiyat yoksa) boş. | Hayır | Hayır |
| **Sınıflandırıldı** | Kalite sınıfı verildi; fiyat varsa değer hesaplandı. Ödeme bekliyor. | Fiyat varsa evet | Evet |
| **Reddedildi** | Kalite "Ret". Ödenmez. | 0 | Hayır |
| **Ödendi** | Ödeme kaydedildi. Hiçbir alanı değişmez. | Evet | Evet |

### Olaylar

| Olay | Kim | İlgili senaryo |
|---|---|---|
| tart | Kantar görevlisi | UC-02 |
| sınıf ver (1./2./3.) | Kalite uzmanı | UC-04 |
| ret ver | Kalite uzmanı | UC-04 |
| fiyat bağla | Sistem (yönetici fiyat girince) | UC-03 |
| tartımı düzelt | Kantar görevlisi | UC-07 |
| öde | Muhasebe | UC-06 |
| iptal et | ? | Senaryoda yok (B-38) |
| itiraz et | Üretici | Senaryoda yok (B-11, B-39) |

### Geçiş tablosu (4 durum × 7 olay = 28 hücre)

| Durum \ Olay | sınıf ver | ret ver | fiyat bağla | tartımı düzelt | öde | iptal et | itiraz et |
|---|---|---|---|---|---|---|---|
| **Tartıldı** | Sınıflandırıldı | Reddedildi | Tartıldı [fiyat yok] · — [fiyat var] | Tartıldı [gerekçe var] · — [gerekçe yok] | — | **?** | — |
| **Sınıflandırıldı** | — | — | Sınıflandırıldı [değer yok] · — [değer var] | Sınıflandırıldı [gerekçe var] · — [gerekçe yok] | Ödendi [değer var] · — [değer yok] | **?** | **?** |
| **Reddedildi** | — | — | — | — | — | **?** | **?** |
| **Ödendi** | — | — | — | — | — | **?** | **?** |

**Sayım:** 7 hücrede karar verilmiş geçiş var (5'i koşullu) · 14 "—" hücresi · **7 "?" hücresi** · toplam 28.

### "?" hücreleri → müşteri soruları

| Hücre | Soru | Belirsizlik |
|---|---|---|
| Tartıldı × iptal et | Görevli yanlış üreticiyi seçip tartım yaptıysa teslimat iptal edilebilir mi, yoksa düzeltme mi yapılır? İptal edilen teslimat raporlarda görünmeli mi? | B-38 |
| Sınıflandırıldı × iptal et | Kalite verildikten sonra (stoka girmişken) teslimat iptal edilebilir mi? Stok ne olur? | B-38 |
| Reddedildi × iptal et | Reddedilen ürünü üretici geri götürünce kayıt nasıl kapanır? | B-07 |
| Ödendi × iptal et | Hatalı yapılmış bir ödeme nasıl geri alınır? Teslimat tekrar "ödenmemiş" mi olur, düzeltme kaydı mı eklenir? | B-26 |
| Sınıflandırıldı × itiraz et | Üretici kalite sınıfına itiraz ederse ne olur? İtiraz sürerken ödeme durur mu? | B-11 |
| Reddedildi × itiraz et | Ret kararına itiraz edilebilir mi? Kabul edilirse teslimat yeniden sınıflandırılır mı? | B-39 |
| Ödendi × itiraz et | Ödeme yapıldıktan sonra kaliteye itiraz edilebilir mi? | B-11 |

### Eksik geçiş avı (H6-S9 NOT: "Bu durumda hiçbir şey olmazsa ne olur?")

| Durum | Hiçbir şey olmazsa | Soru | Belirsizlik |
|---|---|---|---|
| Tartıldı | Kalite hiç verilmezse teslimat sonsuza kadar bekler | Tartılmış ama sınıflandırılmamış bir teslimat ne kadar bekleyebilir? Sezon sonunda ne olur? | B-40 |
| Tartıldı / Sınıflandırıldı | O gün fiyat hiç girilmezse değer hiç hesaplanmaz | Fiyatı hiç girilmeyen bir günün teslimatları hangi fiyattan hesaplanır? | B-15 |
| Sınıflandırıldı | Ödeme hiç yapılmazsa | Ödeme için bir son tarih var mı? | B-22, B-40 |

---

## DM-2 Avans

```mermaid
stateDiagram-v2
    [*] --> Acik : avans ver [tutar > 0, toplam ≤ 50.000]
    Acik --> KismenMahsup : mahsup et [mahsup < kalan]
    Acik --> Kapandi : mahsup et [mahsup = kalan]
    KismenMahsup --> KismenMahsup : mahsup et [mahsup < kalan]
    KismenMahsup --> Kapandi : mahsup et [mahsup = kalan]
    Kapandi --> [*]
```

### Geçiş tablosu (3 durum × 3 olay = 9 hücre)

| Durum \ Olay | mahsup et (ödeme sırasında) | nakit iade al | iptal et |
|---|---|---|---|
| **Açık** | Kısmen mahsup [mahsup < kalan] · Kapandı [mahsup = kalan] | **?** | **?** |
| **Kısmen mahsup** | Kısmen mahsup [mahsup < kalan] · Kapandı [mahsup = kalan] | **?** | — |
| **Kapandı** | — | — | — |

"mahsup > kalan" durumu oluşamaz: ödeme sırasında düşülen avans en fazla kalan avans kadardır (V-12).

| Hücre | Soru | Belirsizlik |
|---|---|---|
| Açık / Kısmen mahsup × nakit iade al | Üretici avansı ürünle değil nakitle geri ödeyebilir mi? | B-18 |
| Açık × iptal et | Yanlışlıkla verilen avans iptal edilebilir mi? Kim yapar? | B-26 |
| (Sezon sonu) | Sezon bittiğinde açık kalan avans ne olur? | B-19 |

> Hiçbir mahsup olmayan avans "Açık" durumda sonsuza kadar kalabilir → B-19 sorusu bunu da kapsar.

---

## DM-3 Kullanıcı oturumu (otomasyon paneli)

Ürünün değil yönetim panelinin parçasıdır (`otomasyon/kullanicilar.py`).

```mermaid
stateDiagram-v2
    [*] --> Kapali : hesap aç
    Kapali --> Acik : giriş [şifre doğru, hesap etkin]
    Acik --> Kapali : çıkış / 12 saat doldu / şifre değişti
    Kapali --> Kilitli : 5 hatalı giriş
    Kilitli --> Kapali : en çok 5 dakika sonra
    Acik --> Pasif : yönetici hesabı kapatır
    Kapali --> Pasif : yönetici hesabı kapatır
    Pasif --> Kapali : yönetici hesabı açar
```

| Durum \ Olay | doğru şifre | 5. hatalı şifre | çıkış / süre / şifre değişikliği | hesabı kapat | hesabı aç |
|---|---|---|---|---|---|
| **Kapalı** | Açık | Kilitli | — | Pasif | — |
| **Açık** | yeni oturum açılır, eskisi sürer | yalnızca yeni girişler kilitlenir | Kapalı | Pasif | — |
| **Kilitli** | — (`GECICI_KILIT`) | — | — | Pasif | — |
| **Pasif** | — (`HESAP_PASIF`) | — | — | — | Kapalı |

Koşul: son etkin yöneticinin hesabı kapatılamaz (`SON_YONETICI`). Kilit bellekte tutulur; sunucu yeniden başlarsa sıfırlanır.

> Bu makine kodun davranışından çizildi ve 2026-12-22'de geçici bir veritabanında elle koşuldu. **Test paketinde DM-3 için otomatik test yoktur.**

---

## DM-4 Günlük fiyat

```mermaid
stateDiagram-v2
    [*] --> Girilmedi : gün başlar
    Girilmedi --> Girildi : fiyat gir [üç sınıf da dolu, > 0]
    Girildi --> Girildi : yeniden gir / yeni sürüm
```

Yeniden girişte eski sürüm silinmez. Fiyatı sabitlenmiş teslimat etkilenmez (INV-09).

---

## Durum makinelerinden türetilen testler (H6-S11)

Kurallar: her geçiş için en az bir **olumlu** test · her "—" hücresi için bir **olumsuz** test ("değişiklik yok + hata") · her koşul için sınırın **iki yanında** birer test.
Hocanın hedefi (H10-S24): en az "her geçişi sına" düzeyi; kritik durumlarda "—" hücreleri için olumsuz testler de.

### DM-1 Teslimat

| No | Tür | Başlangıç durumu | Olay | Beklenen | İlgili AC |
|---|---|---|---|---|---|
| T-DM1-01 | Olumlu | (yok) | tart, brüt 520,0 / dara 20,0 | Tartıldı, net 500,0 | AC-04 |
| T-DM1-02 | Olumlu | Tartıldı | 2. sınıf ver | Sınıflandırıldı, değer hesaplandı, stok arttı | AC-14 |
| T-DM1-03 | Olumlu | Tartıldı | ret ver | Reddedildi, değer 0, stok değişmedi | AC-15 |
| T-DM1-04 | Olumlu | Tartıldı (fiyat yok) | fiyat bağla | Tartıldı, fiyat atandı | AC-11 |
| T-DM1-05 | Olumlu | Tartıldı | tartımı düzelt, gerekçeli | Tartıldı, yeni net, iz kaydı | AC-26 |
| T-DM1-06 | Olumlu | Sınıflandırıldı (değer yok) | fiyat bağla | Sınıflandırıldı, değer hesaplandı | AC-11 |
| T-DM1-07 | Olumlu | Sınıflandırıldı | tartımı düzelt, gerekçeli | Sınıflandırıldı, yeni değer ve stok | AC-26 |
| T-DM1-08 | Olumlu | Sınıflandırıldı (değer var) | öde | Ödendi | AC-20 |
| T-DM1-09 | Olumsuz | Tartıldı | öde | GECERSIZ_DURUM, durum değişmez | AC-24 |
| T-DM1-10 | Olumsuz | Tartıldı (fiyat var) | fiyat bağla | Fiyat değişmez (dondurulmuş) | AC-08 |
| T-DM1-11 | Olumsuz | Tartıldı | tartımı düzelt, gerekçesiz | Hata, net değişmez | UC-07 1b |
| T-DM1-12 | Olumsuz | Sınıflandırıldı | sınıf ver | GECERSIZ_DURUM, sınıf değişmez | AC-16 |
| T-DM1-13 | Olumsuz | Sınıflandırıldı | ret ver | GECERSIZ_DURUM, durum değişmez | AC-16 |
| T-DM1-14 | Olumsuz | Sınıflandırıldı (değer var) | fiyat bağla | Değer değişmez | AC-08 |
| T-DM1-15 | Olumsuz | Sınıflandırıldı (değer yok) | öde | DEGER_HESAPLANMADI | AC-24 |
| T-DM1-16 | Olumsuz | Reddedildi | sınıf ver | GECERSIZ_DURUM | — |
| T-DM1-17 | Olumsuz | Reddedildi | öde | GECERSIZ_DURUM | AC-24 |
| T-DM1-18 | Olumsuz | Reddedildi | tartımı düzelt | GECERSIZ_DURUM | — |
| T-DM1-19 | Olumsuz | Ödendi | öde | ZATEN_ODENDI, tek ödeme kaydı | AC-23 |
| T-DM1-20 | Olumsuz | Ödendi | tartımı düzelt | GECERSIZ_DURUM, net değişmez | AC-27 |
| T-DM1-21 | Olumsuz | Ödendi | sınıf ver | GECERSIZ_DURUM | — |
| T-DM1-22 | Sınır | (yok) | tart, brüt 20,0 / dara 20,0 | Red, teslimat oluşmaz | AC-05 |
| T-DM1-23 | Sınır | (yok) | tart, brüt 20,1 / dara 20,0 | Tartıldı, net 0,1 | AC-05 |
| T-DM1-24 | Eşzamanlı | Sınıflandırıldı | aynı anda iki "öde" | Biri Ödendi, diğeri ZATEN_ODENDI | AC-25 |

Kalan "—" hücreleri (Reddedildi/Ödendi × ret ver, fiyat bağla; Tartıldı × itiraz et) aynı kalıpla teste dönüşür; "?" hücreleri cevaplanınca yeni testler eklenecek.

### DM-2 Avans

| No | Tür | Başlangıç | Olay | Beklenen | İlgili AC |
|---|---|---|---|---|---|
| T-DM2-01 | Olumlu | (yok) | 10.000,00 avans ver | Açık, kalan 10.000,00 | AC-17 |
| T-DM2-02 | Sınır | Açık, kalan 10.000,00 | hak edişi 4.900,00 olan ödeme | Kısmen mahsup, kalan 5.100,00 | AC-21 |
| T-DM2-03 | Sınır | Açık, kalan 10.000,00 | hak edişi tam 10.000,00 olan ödeme | Kapandı, kalan 0,00 | — |
| T-DM2-04 | Sınır | Açık, kalan 10.000,00 | hak edişi 196.000,00 olan ödeme | Kapandı, düşülen 10.000,00 | AC-20 |
| T-DM2-05 | Olumsuz | Kapandı | yeni ödeme | Bu avanstan mahsup yapılmaz | — |

---

## Veri tipi tasarımı: geçersiz durumları yazılamaz kılmak (H6-S21/S22)

**Bayrak tuzağı:** Durumu `tartildi`, `siniflandirildi`, `reddedildi`, `odendi` gibi dört ayrı evet/hayır alanıyla tutmak 2⁴ = **16 kombinasyon** üretir; bunların yalnızca 4'ü anlamlıdır ("hem reddedildi hem ödendi" gibi saçma durumlar yazılabilir hâle gelir). Agent'lar bu tasarımı sık yapar.

**Kural (Minsky: "Make illegal states unrepresentable"):** Durum **tek bir enum alanında** tutulur ve değerleri yukarıdaki kutularla birebir aynıdır. Gösterim dilden bağımsızdır (H6 NOT: Python'da `Enum`, Java'da `enum`, TypeScript'te birleşim tipi).

```text
TeslimatDurumu = TARTILDI | SINIFLANDIRILDI | REDDEDILDI | ODENDI
KaliteSinifi   = BIRINCI | IKINCI | UCUNCU          (Ret bir sınıf değil, bir durumdur)
AvansDurumu    = ACIK | KISMEN_MAHSUP | KAPANDI

Kg    = ondalık sayı, 1 basamak (0,1 kg), > 0
Para  = ondalık sayı, 2 basamak (kuruş)   — float YASAK (V-09)
```

Ek kurallar:
- Kalite sınıfı yalnızca `SINIFLANDIRILDI` ve `ODENDI` durumlarında dolu olabilir.
- Ödeme bilgisi yalnızca `ODENDI` durumunda vardır.
- Geçişler tek bir yerde (teslimat modülünün içinde) yapılır; başka modül durumu doğrudan değiştiremez (Hafta 7 bağlantısı: derin modül).
