# Kapsam Diyagramı (Bağlam Diyagramı)

**Yöntem (H5-S8/S9, DeMarco 1978):** Ortada tek kutu (sistem), etrafında dış varlıklar. **Her okun üstünde ne aktığı yazar.** Sistemin içi gösterilmez. "Eksik bir kutu eksik bir gereksinim demektir."

Bu çizim Hafta 9'da C4 modelinin **bağlam düzeyi** olarak da kullanılacak.

```mermaid
flowchart LR
    SYS(["<b>Fıstık Alım ve<br/>Üretici Ödeme Sistemi</b>"])

    URT["Üretici"]
    KAN["Kantar görevlisi"]
    KAL["Kalite uzmanı"]
    YON["Yönetici"]
    MUH["Muhasebe"]
    KC["Kantar cihazı<br/><i>(dış sistem)</i>"]
    BNK["Banka<br/><i>(dış sistem)</i>"]
    ALC["Fıstık alıcısı"]

    URT -- "kimlik ve iletişim bilgileri" --> SYS
    SYS -- "teslimat makbuzu, ödeme dökümü" --> URT

    KAN -- "teslimat açma, brüt/dara ağırlığı" --> SYS
    SYS -- "net ağırlık, teslimat no" --> KAN

    KC -. "okunan ağırlık (B-06: AÇIK)" .-> SYS

    KAL -- "kalite sınıfı" --> SYS
    SYS -- "sınıflandırılacak teslimatlar" --> KAL

    YON -- "günlük sınıf fiyatları" --> SYS
    SYS -- "günlük alım, stok, borç raporları" --> YON

    MUH -- "avans verme, ödeme onayı" --> SYS
    SYS -- "hak ediş, kesinti, avans mahsubu, ödenecek tutar" --> MUH

    ALC -- "satın alınan sınıf, kg, fiyat (muhasebe girer)" --> SYS

    SYS -. "ödeme talimatı (B-23: AÇIK)" .-> BNK
    BNK -. "ödeme sonucu (B-23: AÇIK)" .-> SYS
```

Kesikli oklar, sınırın neresinde olduğu henüz belli olmayan bağlantılardır (bkz. aşağıdaki "Açık sınır kararları").

## Akış tablosu

| Dış varlık | Sisteme giren | Sistemden çıkan | Belirsizlik |
|---|---|---|---|
| Üretici | Kimlik ve iletişim bilgileri (kayıt sırasında) | Teslimat makbuzu, ödeme dökümü | B-27, B-34 |
| Kantar görevlisi | Teslimat açma (hangi üretici), brüt ve dara ağırlığı | Net ağırlık, teslimat no | B-03, B-05 |
| Kantar cihazı | Okunan ağırlık | — | B-06 |
| Kalite uzmanı | Teslimatın kalite sınıfı | Sınıflandırma bekleyen teslimatlar | B-08, B-11 |
| Yönetici | Günlük sınıf fiyatları | Günlük alım, stok ve borç raporları | B-12 … B-14, B-33 |
| Muhasebe | Avans verme, ödeme onayı | Hak ediş, kesinti, avans mahsubu, ödenecek tutar | B-17 … B-26 |
| Banka | Ödeme sonucu | Ödeme talimatı | B-23 |

## Sistemin İÇİNDE olanlar (biz inşa ediyoruz)
- Üretici kaydı ve sorgusu
- Teslimat kaydı, tartım (net ağırlık hesabı)
- Kalite sınıfının teslimata işlenmesi
- Günlük fiyatların tutulması ve teslimata uygulanması
- Avans kaydı, kesinti ve avans mahsubu hesabı, ödeme kaydı
- Kalite sınıfı bazında depo stoku
- Raporlar

## Sistemin DIŞINDA olanlar (yalnızca konuşuyoruz ya da hiç dokunmuyoruz)
- **Kantar cihazının kendisi:** Ağırlığı ölçmek kantarın işidir; biz yalnızca okunan değeri alırız.
- **Banka:** Parayı göndermek bankanın işidir. Banka sistemi yazılmayacak; gerekirse **sahte bir banka bağdaştırıcısı** ile test edilecek (H8-S10).
- **Kalitenin fiziksel ölçümü** (nem ölçer, numune): Sonuç sınıf olarak sisteme girer.
- **Fiyatın belirlenmesi:** Fiyatı yönetici (ya da borsa) belirler; sistem yalnızca kaydeder.
- **Sevkiyat, fire, satış iadesi ve alıcıdan tahsilat** (V-20 varsayımıyla; B-31, B-46 AÇIK). Depodan satış 22.12.2026'da kapsama alındı.
- **Muhasebe ve vergi beyannamesi sistemleri.**

> Hocanın uyarısı (H5-S7): Sınır yazılmazsa agent "sahte bir ödeme sistemi yazar, … demoda çalışır, gerçek dünyaya bağlanınca çöker". Bu liste agent'a verilecek bağlamın parçasıdır.

## Açık sınır kararları (müşteriye sorulacak)

| Soru | Seçenekler | Belirsizlik |
|---|---|---|
| Kantar sisteme bağlı mı? | (a) Bağlı, ağırlığı kendisi gönderir → kantar cihazı bir dış sistemdir. (b) Görevli elle girer → kantar cihazı diyagramdan çıkar. | B-06 |
| Ödeme banka üzerinden mi yapılıyor? | (a) Sistem bankaya talimat gönderir → banka dış sistemdir. (b) Ödeme dışarıda yapılır, sisteme "ödendi" işlenir → banka diyagramdan çıkar (V-13). | B-23 |
| Fiyat bir dış kaynaktan mı geliyor? | (a) Yönetici girer. (b) Ticaret borsasından alınır → borsa yeni bir dış varlık olur. | B-14 |
| Üretici sistemi kullanıyor mu? | (a) Kullanmıyor, yalnızca makbuz alır. (b) Kendi hesabını görür → yeni bir arayüz ve güvenlik gereksinimi. | B-34 |
| Depodan çıkış kapsamda mı? | (a) Hayır. (b) Evet → "Alıcı" yeni bir dış varlık olur. **Şimdilik (b), yalnızca satış** (V-20). | B-31 |
