# Kabul Kriterleri

**Tanım (H5-S19):** Bir isteğin "bitti" sayılması için sağlanması gereken, dışarıdan gözlenebilen ve test edilebilen koşul.

**Biçim (H5-S20/S21, North 2006):** **Verilen** (olaydan önceki durum) · **Olduğunda** (tek bir olay) · **O zaman** (gözlenebilir sonuç).

**İyi kriterin dört özelliği (H5-S23):** somut değerler · test edilebilir · dışarıdan gözlenebilir · tek olay.
"Veritabanından satır silinir" bir kabul kriteri değildir; doğrusu "listede artık görünmez".

**Bu dosyadaki kurallar:**
- Değerler çalışma varsayımlarına dayanır; her kriterin "Dayanak" satırında **[V-xx]** ve **B-xx** yazar. Müşteri cevap verince değerler değişebilir.
- Red durumlarında hem hata hem de **"durum değişmez"** yazılır (H5-S21).
- **Hata kodları geçicidir.** Arayüz sözleşmesi elimize geçince sözleşmedeki kodlarla değiştirilecek. Gizli testler sözleşme üzerinden çalışır.
- Örnek fiyatlar (yalnızca biçim için): 1. sınıf **400,00 TL/kg**, 2. sınıf **350,00 TL/kg**, 3. sınıf **300,00 TL/kg**.
- Bu kriterler Hafta 9'daki kara kutu doğrulama paketinin çekirdeğidir (H5-S26).

---

## 1. Üretici kaydı (UC-01)

**AC-01 Yeni üretici kaydı**
- **Verilen** TC kimlik no 12345678901 ile kayıtlı üretici yok
- **Olduğunda** görevli TC 12345678901, ad "Ahmet Yılmaz", telefon "05321234567" ile kayıt yapar
- **O zaman** kayıt kabul edilir ve bir üretici no döner
- **Ve** üretici TC 12345678901 ile sorgulandığında "Ahmet Yılmaz" görünür
- *Dayanak:* [V-16], B-27

**AC-02 Aynı TC ile ikinci kayıt reddedilir**
- **Verilen** TC 12345678901 ile kayıtlı "Ahmet Yılmaz" var
- **Olduğunda** görevli aynı TC ile "Mehmet Demir" adına kayıt yapar
- **O zaman** kayıt `URETICI_ZATEN_KAYITLI` hatasıyla reddedilir
- **Ve** TC 12345678901 sorgusu hâlâ "Ahmet Yılmaz" gösterir; üretici sayısı değişmez
- *Dayanak:* [V-16], B-27

**AC-03 TC kimlik no biçimi** — sınır örnekleri

| TC kimlik no | Beklenen |
|---|---|
| 10 hane (1234567890) | Red: `GECERSIZ_TC` |
| 11 hane (12345678901) | Kabul |
| 12 hane (123456789012) | Red: `GECERSIZ_TC` |
| Harf içeren (1234567890A) | Red: `GECERSIZ_TC` |
| Boş | Red: `ZORUNLU_ALAN_EKSIK` |

> Müşteri sorusu: TC kimlik no'nun resmî doğrulama algoritması (kontrol haneleri) da uygulanacak mı? (B-27)

---

## 2. Teslimat ve tartım (UC-02)

**AC-04 Net ağırlık hesaplanır**
- **Verilen** "Ahmet Yılmaz" kayıtlı
- **Olduğunda** görevli onun için brüt 520,0 kg, dara 20,0 kg ile teslimat açar
- **O zaman** teslimat "Tartıldı" durumunda, net ağırlığı 500,0 kg olarak görünür
- *Dayanak:* [V-05], B-03

**AC-05 Ağırlık sınırları** — sınır örnekleri

| Brüt (kg) | Dara (kg) | Beklenen |
|---|---|---|
| 20,0 | 20,0 | Red: `GECERSIZ_AGIRLIK` (net 0) |
| 20,1 | 20,0 | Kabul, net 0,1 |
| 500,0 | 0,0 | Kabul, net 500,0 |
| 500,0 | 500,1 | Red: `GECERSIZ_AGIRLIK` (dara > brüt) |
| −1,0 | 0,0 | Red: `GECERSIZ_AGIRLIK` |
| 500,05 | 0,0 | Red: `GECERSIZ_AGIRLIK` (0,1 kg'dan hassas) |

Her red durumunda teslimat oluşmaz; üreticinin teslimat listesi değişmez.
*Dayanak:* [V-05], B-03, B-04. Müşteri sorusu: dara 0 olabilir mi? Bir teslimatın en büyük ağırlığı var mı?

**AC-06 Kayıtsız üreticiye teslimat açılmaz**
- **Verilen** TC 99999999999 ile kayıtlı üretici yok
- **Olduğunda** görevli bu TC için teslimat açmaya çalışır
- **O zaman** `URETICI_BULUNAMADI` hatası döner ve teslimat oluşmaz
- *Dayanak:* [V-16], B-28

**AC-07 Aynı gün ikinci teslimat ayrı teslimattır**
- **Verilen** "Ahmet Yılmaz"ın bugün 300,0 kg net bir teslimatı var
- **Olduğunda** görevli aynı gün onun için net 200,0 kg'lık yeni teslimat açar
- **O zaman** üreticinin bugünkü teslimat listesinde iki ayrı teslimat görünür: 300,0 kg ve 200,0 kg
- *Dayanak:* [V-06], **B-01 (AÇIK — müşteri saati 1'in 3. sorusu)**

**AC-08 Fiyat tartım anında dondurulur**
- **Verilen** bugün 09:00'da 1. sınıf fiyatı 400,00 TL/kg girildi
- **Ve** 10:00'da net 500,0 kg'lık bir teslimat tartıldı
- **Ve** 14:00'te 1. sınıf fiyatı 420,00 TL/kg olarak değiştirildi
- **Olduğunda** 15:00'te bu teslimat 1. sınıf olarak sınıflandırılır
- **O zaman** teslimatın birim fiyatı 400,00 TL/kg, değeri 200.000,00 TL görünür
- *Dayanak:* [V-01], **B-02 (AÇIK — müşteri saati 1'in 1. sorusu)**

**AC-09 Fiyat değişim anının sınırı** — sınır örnekleri

1. sınıf fiyatı 09:00'da 400,00, 14:00:00'da 420,00 oldu.

| Tartım zamanı | Beklenen birim fiyat |
|---|---|
| 13:59:59 | 400,00 |
| 14:00:00 | **?** (müşteri sorusu) — varsayım: 420,00 |
| 14:00:01 | 420,00 |

*Dayanak:* [V-01], B-02. Müşteri sorusu: "Fiyatın değiştiği saniyede tartılan ürün eski mi, yeni fiyatı alır?"

**AC-10 Fiyat girilmemiş günde tartım**
- **Verilen** bugün için hiç fiyat girilmemiş
- **Olduğunda** görevli net 500,0 kg'lık bir teslimat tartar
- **O zaman** teslimat "Tartıldı" durumunda kaydedilir ve birim fiyatı "belirlenmedi" olarak görünür
- *Dayanak:* [V-03], **B-15 (AÇIK)**

---

## 3. Günlük fiyat (UC-03)

**AC-11 Fiyat girilince fiyatsız teslimatlar fiyat alır**
- **Verilen** bugün fiyat girilmeden tartılmış net 500,0 kg'lık bir teslimat var
- **Olduğunda** yönetici 11:00'de bugünün fiyatlarını 400,00 / 350,00 / 300,00 TL/kg olarak girer
- **O zaman** o teslimatın birim fiyatları bu değerler olarak görünür
- *Dayanak:* [V-03], B-15

**AC-12 Fiyat sınırları** — sınır örnekleri

| Girilen fiyat (TL/kg) | Beklenen |
|---|---|
| 0,00 | Red: `GECERSIZ_FIYAT` |
| 0,01 | Kabul |
| −5,00 | Red: `GECERSIZ_FIYAT` |
| 400,005 | Red: `GECERSIZ_FIYAT` (kuruştan hassas) |

Red durumunda o günün fiyatları değişmez. *Dayanak:* [V-02], [V-09], B-13. Müşteri sorusu: fiyatın bir üst sınırı ya da önceki güne göre en fazla değişim oranı var mı?

**AC-13 Eksik sınıf fiyatı reddedilir**
- **Verilen** bugün için fiyat girilmemiş
- **Olduğunda** yönetici yalnızca 1. ve 2. sınıf fiyatını girer
- **O zaman** `EKSIK_SINIF_FIYATI` hatası döner ve bugün için hiçbir fiyat kaydedilmez
- *Dayanak:* [V-02], B-13

---

## 4. Kalite sınıflandırması (UC-04)

**AC-14 Sınıflandırma değeri ve stoku belirler**
- **Verilen** birim fiyatları 400,00 / 350,00 / 300,00 olan, net 500,0 kg'lık "Tartıldı" durumunda bir teslimat
- **Ve** 2. sınıf stoku 1.000,0 kg
- **Olduğunda** kalite uzmanı teslimata 2. sınıf verir
- **O zaman** teslimat "Sınıflandırıldı" durumunda ve değeri 175.000,00 TL görünür
- **Ve** 2. sınıf stoku 1.500,0 kg görünür
- *Dayanak:* [V-07], [V-09], [V-17], B-08, B-30

**AC-15 Ret alan teslimat değersizdir ve stoka girmez**
- **Verilen** net 500,0 kg'lık "Tartıldı" durumunda bir teslimat ve toplam stok 3.000,0 kg
- **Olduğunda** kalite uzmanı teslimata "Ret" verir
- **O zaman** teslimat "Reddedildi" durumunda, değeri 0,00 TL görünür
- **Ve** toplam stok 3.000,0 kg olarak kalır
- *Dayanak:* [V-07], **B-07 (AÇIK)**

**AC-16 Sınıflandırılmış teslimat yeniden sınıflandırılamaz**
- **Verilen** 1. sınıf verilmiş, "Sınıflandırıldı" durumunda bir teslimat
- **Olduğunda** kalite uzmanı ona 3. sınıf vermeye çalışır
- **O zaman** `GECERSIZ_DURUM` hatası döner; teslimat 1. sınıf ve aynı değerde kalır
- *Dayanak:* [V-07], **B-11 (AÇIK — itiraz süreci)**

---

## 5. Avans (UC-05)

**AC-17 Avans açık avansı artırır**
- **Verilen** "Ahmet Yılmaz"ın açık avansı 0,00 TL
- **Olduğunda** muhasebe ona 10.000,00 TL avans verir
- **O zaman** üreticinin açık avansı 10.000,00 TL görünür
- *Dayanak:* [V-11], B-17

**AC-18 Avans üst sınırı** — sınır örnekleri

Üreticinin açık avansı 40.000,00 TL.

| Yeni avans | Beklenen |
|---|---|
| 10.000,00 | Kabul, açık avans 50.000,00 |
| 10.000,01 | Red: `AVANS_SINIRI_ASILDI`, açık avans 40.000,00 kalır |
| 0,00 | Red: `GECERSIZ_TUTAR` |
| 0,01 | Kabul, açık avans 40.000,01 |

*Dayanak:* [V-11], **B-17 (AÇIK — sınırın kendisi ve neye göre hesaplandığı)**

**AC-19 Aynı avans isteği iki kez işlenmez**
- **Verilen** açık avansı 0,00 TL olan üretici
- **Olduğunda** aynı istek kimliğiyle 10.000,00 TL'lik avans isteği iki kez gönderilir
- **O zaman** açık avans 10.000,00 TL görünür (20.000,00 değil)
- *Dayanak:* UC-05 3a (mükerrer kayıt)

---

## 6. Ödeme (UC-06)

**AC-20 Ödeme dökümü ve avans mahsubu**
- **Verilen** değeri 200.000,00 TL olan "Sınıflandırıldı" durumunda bir teslimat
- **Ve** üreticinin açık avansı 10.000,00 TL
- **Olduğunda** muhasebe bu teslimatın ödemesini onaylar
- **O zaman** ödeme dökümünde şunlar görünür: değer 200.000,00 · kesinti (%2) 4.000,00 · hak ediş 196.000,00 · düşülen avans 10.000,00 · **ödenecek 186.000,00 TL**
- **Ve** teslimat "Ödendi" durumunda, üreticinin açık avansı 0,00 TL görünür
- **Ve** diğer üreticilerin açık avansları değişmez *(dokunulmayanlar)*
- *Dayanak:* [V-10], [V-12], **B-20, B-21 (AÇIK — müşteri saati 1'in 2. sorusu)**

**AC-21 Avans hak edişten büyükse ödeme sıfırdır, kalan avans devreder**
- **Verilen** net 12,5 kg, 1. sınıf, değeri 5.000,00 TL olan "Sınıflandırıldı" bir teslimat
- **Ve** üreticinin açık avansı 10.000,00 TL
- **Olduğunda** muhasebe ödemeyi onaylar
- **O zaman** dökümde: değer 5.000,00 · kesinti 100,00 · hak ediş 4.900,00 · düşülen avans 4.900,00 · **ödenecek 0,00 TL**
- **Ve** üreticinin açık avansı 5.100,00 TL görünür
- *Dayanak:* [V-12], **B-19 (AÇIK)**

**AC-22 Kuruş yuvarlaması**
- **Verilen** 3. sınıf fiyatı 300,05 TL/kg, net 10,1 kg, 3. sınıf verilmiş bir teslimat; açık avans 0,00
- **Olduğunda** muhasebe ödemeyi onaylar
- **O zaman** dökümde: değer 3.030,51 (10,1 × 300,05 = 3.030,505 → yukarı) · kesinti 60,61 (60,6102 → 60,61) · **ödenecek 2.969,90 TL**
- *Dayanak:* [V-09], [V-10], **B-37 (AÇIK — yuvarlama her kalemde mi, toplamda mı?)**

**AC-22b Kayan nokta tuzağı** *(Hafta 9'da doğrulama paketi yazılırken eklendi)*
- **Verilen** 3. sınıf fiyatı 300,45 TL/kg, net 10,1 kg, 3. sınıf verilmiş bir teslimat; açık avans 0,00
- **Olduğunda** muhasebe ödemeyi onaylar
- **O zaman** dökümde: değer **3.034,55** (10,1 × 300,45 = 3.034,545 → yukarı) · kesinti 60,69 (60,691 → 60,69) · **ödenecek 2.973,86 TL**
- *Neden ayrı bir kriter:* AC-22'deki çarpım `float` ile de "tesadüfen" doğru çıkıyor. Bu örnekte `float` çarpımı 3.034,5449999… verir ve 3.034,54'e yuvarlanır; bankacı yuvarlaması (yarımı çifte) da 3.034,54 verir. İkisini de yakalar.
- *Dayanak:* [V-09], [V-10], ADR-006

**AC-23 Ödenmiş teslimat tekrar ödenemez**
- **Verilen** "Ödendi" durumunda bir teslimat ve üreticinin açık avansı 5.000,00 TL
- **Olduğunda** muhasebe aynı teslimat için tekrar ödeme onaylar
- **O zaman** `ZATEN_ODENDI` hatası döner; açık avans 5.000,00 TL kalır ve yeni ödeme kaydı görünmez
- *Dayanak:* değişmez adayı "bir teslimat en fazla bir kez ödenir"

**AC-24 Ödemeye hazır olmayan teslimat ödenemez** — durum tablosu

| Teslimatın durumu | Beklenen |
|---|---|
| Tartıldı | Red: `GECERSIZ_DURUM` |
| Sınıflandırıldı (değeri var) | Kabul |
| Sınıflandırıldı (fiyat yok, değeri yok) | Red: `DEGER_HESAPLANMADI` |
| Reddedildi | Red: `GECERSIZ_DURUM` |
| Ödendi | Red: `ZATEN_ODENDI` |

Her red durumunda teslimat ve açık avans değişmez. *Dayanak:* [V-03], [V-07], [V-13]

**AC-25 Eşzamanlı iki ödeme isteğinden yalnızca biri işlenir**
- **Verilen** değeri 200.000,00 TL olan "Sınıflandırıldı" bir teslimat
- **Olduğunda** aynı teslimat için iki ödeme onayı aynı anda gönderilir
- **O zaman** bir istek başarılı olur, diğeri `ZATEN_ODENDI` döner
- **Ve** teslimat için yalnızca bir ödeme kaydı görünür
- *Dayanak:* UC-06 3a (eşzamanlılık). Hocanın uyarısı: "Eşzamanlılık demoda hiç görülmez" (H5-S12).

---

## 7. Tartım düzeltme (UC-07)

**AC-26 Ödenmemiş teslimatın tartımı düzeltilir ve iz kalır**
- **Verilen** net 500,0 kg, 1. sınıf, değeri 200.000,00 TL olan "Sınıflandırıldı" bir teslimat ve 1. sınıf stoku 2.000,0 kg
- **Olduğunda** görevli brüt 470,0, dara 20,0, gerekçe "kantar sıfırlanmamıştı" ile düzeltme yapar
- **O zaman** teslimatın net ağırlığı 450,0 kg, değeri 180.000,00 TL görünür
- **Ve** 1. sınıf stoku 1.950,0 kg görünür
- **Ve** teslimat geçmişinde eski değer (500,0 kg), yeni değer, gerekçe, düzelten kişi ve zaman görünür
- *Dayanak:* B-05

**AC-27 Ödenmiş teslimatın tartımı düzeltilemez**
- **Verilen** "Ödendi" durumunda net 500,0 kg'lık bir teslimat
- **Olduğunda** görevli tartımı düzeltmeye çalışır
- **O zaman** `GECERSIZ_DURUM` hatası döner; net ağırlık 500,0 kg kalır
- *Dayanak:* [V-15], **B-26 (AÇIK)**

---

## 8. Satış ve alıcı kaydı (UC-09, UC-10)

> 22.12.2026'da eklendi (V-20, ADR-009). HTTP API'sinde satış ucu olmadığı için bu bölüm `tests/birim/test_satis.py` ve `tests/birim/test_alici.py` ile sınanır; kilitli `tests/kabul/` paketi değişmedi.

**AC-28 Satış stoku azaltır**
- **Verilen** 1. sınıf stoku 100,0 kg
- **Olduğunda** 40,0 kg 1. sınıf ürün 500,00 TL/kg fiyatla satılır
- **O zaman** satış tutarı 20.000,00 TL, 1. sınıf stoku 60,0 kg görünür; öteki sınıfların stoku değişmez

**AC-29 Stoktan fazlası satılamaz (sınır)**

| 1. sınıf stoku | Satılmak istenen | Beklenen |
|---|---|---|
| 100,0 kg | 100,0 kg | Kabul; stok 0,0 kg |
| 100,0 kg | 100,1 kg | Red: `STOK_YETERSIZ`; stok 100,0 kg, satış kaydı yok |

**AC-30 Tekrarlanan ve eşzamanlı satış**
- Aynı istek iki kez gönderilirse bir satış kaydı oluşur, stok bir kez azalır.
- Stok 100,0 kg iken aynı anda gelen iki 60,0 kg'lık satıştan biri kabul edilir, diğeri `STOK_YETERSIZ` alır.

**AC-31 Tartım düzeltmesi stoku eksiye düşüremez**
- **Verilen** 1. sınıf stoku 100,0 kg (tek teslimat, ödenmemiş) ve 80,0 kg satış
- **Olduğunda** teslimatın neti 70,0 kg olarak düzeltilmek istenir
- **O zaman** `STOK_YETERSIZ` döner; teslimat 100,0 kg, stok 20,0 kg kalır

**AC-32 Satış yalnızca kayıtlı alıcıya yapılır**
- **Verilen** kayıtlı "Güneş Kuruyemiş" alıcısı
- **Olduğunda** ona 40,0 kg ve 10,0 kg'lık iki satış yapılır (500,00 TL/kg)
- **O zaman** alıcının toplamı 2 satış, 50,0 kg, 25.000,00 TL görünür
- **Ve** kayıtlı olmayan bir alıcı numarasıyla satış `ALICI_BULUNAMADI` ile reddedilir; stok değişmez

**AC-33 Aynı alıcı iki kez kaydedilemez**

| Kayıtlı ad | Girilen ad | Beklenen |
|---|---|---|
| Güneş Kuruyemiş | GÜNEŞ KURUYEMİŞ | Red: `ALICI_ZATEN_KAYITLI` |
| Güneş Kuruyemiş | güneş  kuruyemiş (iki boşluk) | Red: `ALICI_ZATEN_KAYITLI` |
| Güneş Kuruyemiş | Güneş Gıda | Kabul |

---

## İzlenebilirlik özeti

| Kabul kriteri | Senaryo | Belirsizlik |
|---|---|---|
| AC-01 … AC-03 | UC-01 | B-27, B-28 |
| AC-04 … AC-10 | UC-02 | B-01, B-02, B-03, B-04, B-15 |
| AC-11 … AC-13 | UC-03 | B-12, B-13, B-15 |
| AC-14 … AC-16 | UC-04 | B-07, B-08, B-11, B-30 |
| AC-17 … AC-19 | UC-05 | B-17 |
| AC-20 … AC-25 (AC-22b dahil) | UC-06 | B-19, B-20, B-21, B-37 |
| AC-26, AC-27 | UC-07 | B-05, B-26 |
| AC-28 … AC-32 | UC-09 | B-31, B-46 |
| AC-33 | UC-10 | B-46 |

**Toplam:** Kabul paketinin sınadığı 28 kabul kriteri (AC-22b Hafta 9'da eklendi) ve satış için 6 kriter (AC-28 … AC-33), bunların 6'sı sınır ya da durum tablosu içeriyor (AC-03, 05, 09, 12, 18, 24).
