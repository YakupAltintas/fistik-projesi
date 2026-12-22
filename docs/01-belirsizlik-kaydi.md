# Belirsizlik Kaydı

**Proje:** Siirt Fıstığı Alım ve Üretici Ödeme Sistemi
**Sürüm:** 0.1 (taslak) · **Kaynak metin:** Hocanın proje tanımı (H3-S24). Problem tanımı belgesi elimize geçince bu kayıt onunla birleştirilecek.
**Kural (H4-S24):** Cevapsız kalan belirsizlik **AÇIK** diye işaretlenir; asla gizli bir varsayıma dönüşmez. Kayıt her müşteri saatinden sonra güncellenir.

## Sütunlar

| Sütun | Anlamı |
|---|---|
| **No** | B-xx |
| **Cümle** | Belirsizliğin geçtiği ifade (şimdilik proje tanımındaki konu başlığı) |
| **Tür** | Altı türden biri (H4-S20): sözcüksel, yapısal, kapsam, gönderim, muğlaklık, eksiklik |
| **Olası yorumlar** | En az iki yorum |
| **LLM'in sessiz varsayımı** | Bu belirsizliği sormadan kodlatırsak bir LLM'in muhtemelen ne yapacağı (H1-S34, H3 ödevi S4) |
| **Soru** | Müşteriye soracağımız soru (senaryo + seçenek + neden, H4-S25) |
| **Karar** | Müşterinin cevabı. Cevap yoksa **AÇIK** |
| **Kaynak** | Kim, ne zaman, hangi müşteri saatinde söyledi |

**Öncelik:** Y = yüksek (para hesabını ya da durum makinesini doğrudan etkiler), O = orta, D = düşük.

---

## A. Teslimat ve kantar tartımı

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-01 | "Aynı üretici aynı gün iki kez teslimat yaparsa ne olur?" | Eksiklik | (a) İki ayrı teslimat, iki ayrı makbuz. (b) Gün içinde tek teslimatta birleştirilir. (c) İkinci teslimat reddedilir ya da onay ister. | Sınır koymaz, her teslimatı ayrı kayıt yapar. | Ahmet Bey sabah 300 kg, öğleden sonra 200 kg getirdi. Bunlar iki ayrı teslimat mı, tek teslimat mı? Fiyat, kalite ve avans her biri için ayrı mı hesaplanır? Bir günde teslimat sayısına sınır var mı? | Y | AÇIK | — |
| B-02 | "Tartımdan sonra fiyat değişirse hangi fiyat geçerli?" | Eksiklik | (a) Tartım anındaki fiyat. (b) Kalite sınıflandırması anındaki fiyat. (c) Ödeme anındaki fiyat. (d) Gün sonu kapanış fiyatı. | Ödeme anında güncel fiyatı kullanır. | Saat 10:00'da tartım yapıldı, 14:00'te günün fiyatı değişti, ödeme ertesi gün yapılacak. Bu teslimat hangi fiyattan hesaplanır? Neden o an? | Y | AÇIK | — |
| B-03 | "Kantar tartımı" | Eksiklik | (a) Tek tartım, girilen ağırlık net kabul edilir. (b) Brüt (araç/çuval dolu) − dara = net. (c) Çuval başına sabit dara düşülür. | Tek bir "ağırlık" alanı tutar, darayı hiç düşünmez. | Kantarda hangi ağırlıklar okunur: araç dolu/boş mu, çuval mı? Dara nasıl belirlenir: tartılır mı, çuval başına sabit bir değer mi? | Y | AÇIK | — |
| B-04 | "Kantar tartımı" | Muğlaklık | (a) kg tam sayı. (b) 0,1 kg ya da gram hassasiyeti. (c) Yuvarlama yukarı, aşağı ya da en yakına. | `float` kullanır, yuvarlamayı tanımlamaz. | Kantar kaç ondalık hassasiyetle tartar? Hesaplarda kg nasıl yuvarlanır? | O | AÇIK | — |
| B-05 | "Kantar tartımı" | Eksiklik | (a) Tartım bir kez girilince değişmez. (b) Görevli düzeltebilir. (c) Yalnızca yönetici düzeltir ve eski değer kayıtta tutulur. | Kaydın her alanını herkes güncelleyebilir. | Kantar görevlisi yanlış ağırlık girdiğini fark ederse ne olur? Ödeme yapıldıktan sonra da düzeltme yapılabilir mi? Kim yapabilir, iz kalmalı mı? | Y | AÇIK | — |
| B-06 | "Kantar tartımı" | Eksiklik | (a) Kantar sisteme otomatik bağlıdır. (b) Görevli ağırlığı elle girer. | Ağırlığı elle girilen bir alan olarak modeller. | Kantar ağırlığı bilgisayara kendisi mi gönderiyor, yoksa görevli ekrandan okuyup mu yazıyor? Kantar bozulursa ya da bağlantı koparsa tartım nasıl yapılır? | O | AÇIK | — |
| B-07 | "teslim alıyor" | Eksiklik | (a) Tartılan ürün her zaman kabul edilir. (b) Kalite çok düşükse reddedilir. (c) Üretici fiyatı kabul etmezse ürününü geri alabilir. | Reddetme ve geri alma durumu yoktur, her teslimat "kabul" olur. | Bir teslimat tartıldıktan sonra hangi durumlarda geri çevrilir? Üretici fiyatı ya da kaliteyi beğenmezse ürününü geri götürebilir mi? O zaman kayıt ne olur? | Y | AÇIK | — |

## B. Kalite sınıflandırması

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-08 | "Kalite sınıflandırması" | Eksiklik | (a) Birkaç sabit sınıf (ör. 1., 2., 3. sınıf). (b) Ölçülen değerlere (nem, randıman, kusurlu oranı vb.) göre hesaplanan puan. | 3 sınıf uydurur: A, B, C. | Kaç kalite sınıfı var ve sınıfı belirleyen ölçütler neler? Sınıflar arasındaki sınır değerleri nedir? | Y | AÇIK | — |
| B-09 | "Kalite sınıflandırması" | Eksiklik | (a) Kalite sınıfı yalnızca fiyatı belirler. (b) Ayrıca kg'dan kesinti yapılır (nem, fire, yabancı madde). (c) İkisi birden. | Sınıfı fiyat çarpanı olarak kullanır, ağırlık kesintisini atlar. | Nemli ya da yabancı madde içeren ürünün ağırlığından düşülür mü, yoksa yalnızca daha düşük fiyat mı alır? Düşülüyorsa oran nasıl hesaplanır? | Y | AÇIK | — |
| B-10 | "Kalite sınıflandırması" | Kapsam | (a) Her teslimat tek bir sınıf alır. (b) Bir teslimat birden çok sınıfa bölünebilir (ör. 400 kg 1. sınıf, 100 kg 2. sınıf). | Teslimat başına tek sınıf. | Bir teslimatın bir kısmı iyi, bir kısmı kötü çıkarsa ne yapılır? Tek sınıf mı verilir, yoksa ayrı ayrı mı tartılır? | Y | AÇIK | — |
| B-11 | "Kalite sınıflandırması" | Eksiklik | (a) Sınıfı kantar görevlisi verir. (b) Ayrı bir kalite uzmanı verir. (c) Üretici itiraz edebilir ve yeniden bakılır. | Sınıfı kim girerse girsin kabul eder, itiraz süreci yoktur. | Kaliteyi kim belirliyor? Üretici sınıfa itiraz ederse ne olur? İtiraz sürerken teslimatın durumu nedir? | O | AÇIK | — |

## C. Günlük fiyat

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-12 | "Günlük fiyat" | Sözcüksel | (a) Günde bir kez belirlenir, gün boyu sabittir. (b) Gün içinde değişebilir ("günün o anki fiyatı"). | Tarih başına tek fiyat tutar. | Fiyat günde kaç kez belirlenir? Gün içinde değişirse eski fiyattan tartılmış teslimatlar ne olur? (B-02 ile bağlantılı) | Y | AÇIK | — |
| B-13 | "Günlük fiyat" | Yapısal | (a) Tek fiyat, kalite sınıfı çarpanla uygulanır. (b) Her kalite sınıfı için ayrı fiyat girilir. | Tek fiyat × sınıf katsayısı. | Fiyat her kalite sınıfı için ayrı mı açıklanıyor, yoksa tek bir fiyat mı var? | Y | AÇIK | — |
| B-14 | "Günlük fiyat" | Eksiklik | (a) Fiyatı yönetici girer. (b) Dış bir kaynaktan (ör. ticaret borsası) alınır. | Yöneticinin girdiğini varsayar, dış kaynağı düşünmez. | Günün fiyatını kim belirliyor, sisteme kim giriyor? Bir dış kaynağa bağlı mı? | O | AÇIK | — |
| B-15 | "Günlük fiyat" | Eksiklik | (a) Fiyat girilmeden teslimat alınmaz. (b) Teslimat alınır, fiyat sonra bağlanır. (c) Bir önceki günün fiyatı kullanılır. | Bir önceki fiyatı kullanır ya da hata verir. | O gün fiyat henüz açıklanmadıysa kantara gelen üreticinin ürünü alınır mı? Alınırsa fiyatı ne zaman belli olur? | Y | AÇIK | — |
| B-16 | "gün" (günlük fiyat, aynı gün) | Sözcüksel | (a) Takvim günü 00:00–23:59. (b) İş günü (ör. 08:00–18:00). (c) Hasat günü. | Takvim günü, sunucu saat dilimi. | "Aynı gün" ve "günlük" derken gün ne zaman başlayıp biter? Gece yarısına doğru gelen teslimat hangi güne yazılır? | O | AÇIK | — |

## D. Avans ve kesintiler

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-17 | "Avans" | Eksiklik | (a) Hasattan önce üreticiye verilen borç. (b) Teslimat sırasında, değerin bir kısmının peşin ödenmesi. | Avansı bağımsız bir ödeme kaydı olarak tutar, sınır koymaz. | Avans ne zaman ve neden verilir: hasattan önce mi, teslimatta mı? Bir üst sınırı var mı (ör. teslimat değerinin belli bir yüzdesi)? | Y | AÇIK | — |
| B-18 | "Avans" | Eksiklik | (a) Avans ilk ödemeden tamamen düşülür. (b) Taksitle düşülür. (c) Üretici avansı nakit iade edebilir. | Avansı ödemeden düşer, sırayı tanımlamaz. | Üreticiye verilen avans sonraki ödemelerden nasıl düşülür? Hepsi bir anda mı, parça parça mı? | Y | AÇIK | — |
| B-19 | "Avans" | Eksiklik | (a) Avans alacaktan büyük olamaz. (b) Olabilir; üretici borçlu kalır (eksi bakiye). | Eksi bakiyeye izin verir ya da kontrolü hiç yapmaz. | Üretici 10.000 TL avans aldı ama sezon boyunca yalnızca 7.000 TL'lik ürün getirdi. Kalan 3.000 TL ne olur? | Y | AÇIK | — |
| B-20 | "kesintiler" | Kapsam | (a) Yasal kesintiler (ör. vergi/stopaj, borsa tescili). (b) Kurumsal kesintiler (ör. kooperatif aidatı, nakliye). (c) Kalite kesintisi (nem, fire). | Tek bir sabit yüzdeyi "kesinti" olarak uygular. | Bir üreticinin ödemesinden hangi kesintiler yapılır? Her birinin oranı ve neye uygulandığı (brüt tutar mı, net tutar mı) nedir? | Y | AÇIK | — |
| B-21 | "Avans ve kesintiler" | Yapısal | (a) Önce kesintiler, sonra avans düşülür. (b) Önce avans, sonra kesinti. | Sırayı rastgele seçer. | Ödeme hesaplanırken hangi sırayla düşülür: önce kesintiler mi, avans mı? (Sıra kesinti tutarını değiştirebilir.) | Y | AÇIK | — |

## E. Ödeme

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-22 | "ödeme yapıyor" | Eksiklik | (a) Teslimat anında ödenir. (b) Belirli bir vadeyle (ör. 30 gün) ödenir. (c) Sezon sonunda toplu ödenir. | Ödemeyi teslimatla aynı anda yapar. | Üretici parasını ne zaman alır? Her teslimat ayrı mı ödenir, birikip toplu mu ödenir? | Y | AÇIK | — |
| B-23 | "Ödeme" | Eksiklik | (a) Nakit. (b) Banka havalesi (IBAN). (c) İkisi de. | Havale varsayar ama banka entegrasyonunu sahte yazar. | Ödeme nasıl yapılır: nakit mi, havale mi? Banka sistemine bağlanacak mıyız, yoksa ödeme dışarıda yapılıp sisteme "ödendi" diye mi işlenir? | Y | AÇIK | — |
| B-24 | "Ödeme" | Eksiklik | (a) Bir teslimat tek seferde ödenir. (b) Kısmi ödemeler yapılabilir. | Tek seferde tam ödeme. | Bir teslimatın parası birkaç parça hâlinde ödenebilir mi? | O | AÇIK | — |
| B-25 | "Ödeme" | Gönderim | (a) Para her zaman üreticinin kendisine ödenir. (b) Vekile, akrabaya ya da aracıya ödenebilir. | Teslimatı getiren kişiye öder. | Teslimatı üreticinin oğlu getirdi. Para kime ödenir? Bunun için vekâlet ya da kayıt gerekiyor mu? | O | AÇIK | — |
| B-26 | "Ödeme" | Eksiklik | (a) Yapılan ödeme geri alınamaz. (b) Hatalı ödeme iptal edilip yeniden yapılabilir. | Ödeme kaydını silip yeniden oluşturur. | Yanlış tutar ödenirse nasıl düzeltilir? Eski kayıt silinir mi, düzeltme kaydı mı eklenir? | Y | AÇIK | — |

## F. Üretici kaydı

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-27 | "Üretici kaydı" | Eksiklik | (a) Ad-soyad ve telefon yeter. (b) TC kimlik no, IBAN, adres, bahçe bilgisi zorunlu. | Ad, telefon, e-posta ister; benzersizlik kontrolü yapmaz. | Bir üreticiyi kaydetmek için hangi bilgiler zorunlu? Aynı kişinin iki kez kaydedilmesini nasıl önlüyoruz? | O | AÇIK | — |
| B-28 | "Üretici kaydı" | Eksiklik | (a) Kayıtsız üreticinin ürünü alınmaz. (b) Alınır, kayıt kantarda hızlıca açılır. | Teslimatı reddeder ya da üreticiyi otomatik oluşturur. | Sistemde kaydı olmayan biri kantara ürün getirirse ne yapılır? | O | AÇIK | — |
| B-29 | "Bir alım firması ya da kooperatif" | Sözcüksel | (a) Alım firması: üretici dışarıdan bir satıcıdır. (b) Kooperatif: üretici ortaktır; aidat, ortaklık payı, farklı fiyat olabilir. | Bu ayrımı görmez, tek tip üretici modeller. | Sistemi bir firma mı, kooperatif mi kullanacak? Kooperatifse ortak olan ve olmayan üreticiler farklı mı işlem görür? | Y | AÇIK | — |

## G. Depo stoku

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-30 | "Depo stoku" | Yapısal | (a) Toplam kg tutulur. (b) Kalite sınıfı bazında kg tutulur. (c) Teslimat/parti bazında tutulur. | Toplam kg tutar. | Depoda stoku nasıl görmek istiyorsunuz: toplam mı, kalite sınıfına göre mi, parti parti mi? | O | AÇIK | — |
| B-31 | "Depo stoku" | Kapsam | (a) Sistem yalnızca girişleri tutar. (b) Satış ya da sevkiyat çıkışları da sistemde. (c) Fire ve kuruma kaybı da düşülür. | Yalnızca girişleri tutar. | Depodan fıstık çıkışı (satış, sevkiyat, fire) bu sistemin işi mi? | O | AÇIK (V-20: satış sistemde, fire değil) | ADR-009 |
| B-32 | "Depo stoku" | Eksiklik | (a) Stok tartımla artar. (b) Stok kalite sınıflandırmasından ya da ödemeden sonra artar. | Tartımla artırır. | Bir teslimat depoya hangi anda girmiş sayılır: tartıldığında mı, kabul edildiğinde mi? Reddedilen teslimat stoktan nasıl düşer? | O | AÇIK | — |
| B-46 | "Satış" | Eksiklik | (a) Satış kesindir. (b) İptal ve iade olabilir. (c) Alıcının borcu ve ödemesi de izlenir. | İptali sessizce ekler ya da hiç sormaz. | Yanlış girilen satış nasıl düzeltilir? Alıcıdan tahsilat bu sistemde mi izlenecek, alıcının kaydı tutulacak mı? | O | AÇIK (V-20: kesin, tahsilat yok; alıcı kaydı var: ad ve telefon) | ADR-009 |

## H. Raporlama, kullanıcılar ve kalite nitelikleri

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-33 | "Raporlama" | Muğlaklık | (a) Günlük alım raporu. (b) Üretici hesap ekstresi. (c) Stok raporu. (d) Ödeme ve borç raporu. | Birkaç genel rapor uydurur. | Hangi raporlara ihtiyacınız var, kim, ne sıklıkla kullanıyor? Bir raporun "zamanında" hazır olması ne demek? | O | AÇIK | — |
| B-34 | (Tanımda yok: kullanıcılar) | Eksiklik | (a) Tek kullanıcı her şeyi yapar. (b) Roller var: kantar görevlisi, kalite uzmanı, muhasebe, yönetici. (c) Üretici kendi hesabını görebilir. | Tek "admin" kullanıcısı. | Sistemi kimler kullanacak, her biri neyi yapabilmeli? Üretici kendi teslimat ve ödemelerini görebilecek mi? | Y | AÇIK | — |
| B-35 | (Tanımda yok: yoğunluk) | Muğlaklık | Hasatta günde onlarca da olabilir, yüzlerce de. | Yükü hiç düşünmez. | Hasat döneminde en yoğun günde kaç teslimat olur? Kantarda bir tartım en fazla ne kadar sürmeli? | O | AÇIK | — |
| B-36 | (Tanımda yok: kesinti) | Eksiklik | (a) İnternet yoksa sistem çalışmaz. (b) Kantar internetsiz çalışır, sonra eşitler. | Her zaman bağlantı olduğunu varsayar. | İnternet ya da sunucu kesilirse kantarda tartım durur mu, yoksa çevrimdışı devam edip sonra mı eşitlenir? | O | AÇIK | — |
| B-37 | (Tanımda yok: para) | Muğlaklık | (a) Kuruş hassasiyeti, standart yuvarlama. (b) Tam TL'ye yuvarlama. | `float` ile para hesaplar, yuvarlamayı tanımlamaz. | Ödeme tutarları kuruşlu mu hesaplanır? Yuvarlama nerede ve nasıl yapılır (her kalemde mi, toplamda mı)? | Y | AÇIK | — |

## I. Durum makinesinden çıkanlar (Hafta 6, geçiş tablosundaki "?" hücreleri ve eksik geçiş avı)

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Öncelik | Karar | Kaynak |
|---|---|---|---|---|---|---|---|---|
| B-38 | DM-1: Tartıldı / Sınıflandırıldı × iptal et | Eksiklik | (a) Yanlış açılan teslimat iptal edilir, raporlarda "iptal" görünür. (b) İptal yoktur, yalnızca düzeltme yapılır. (c) Kayıt silinir. | Kaydı siler. | Görevli yanlış üreticiyi seçip tartım yaptıysa ne yapılır? Kalite verilip stoka girdikten sonra da iptal edilebilir mi? | Y | AÇIK | — |
| B-39 | DM-1: Reddedildi × itiraz et | Eksiklik | (a) Ret kesindir. (b) İtiraz kabul edilirse teslimat yeniden sınıflandırılır. | İtiraz süreci yoktur. | Ret verilen bir ürün için üretici itiraz edebilir mi? Kabul edilirse ne olur? | O | AÇIK | — |
| B-40 | DM-1: Tartıldı / Sınıflandırıldı durumunda hiçbir şey olmazsa | Eksiklik | (a) Süre sınırı yok. (b) Belirli süre sonra uyarı verilir. (c) Sezon sonunda kapatılır. | Teslimat sonsuza kadar bekler. | Tartılmış ama kalitesi verilmemiş ya da kalitesi verilmiş ama ödenmemiş bir teslimat ne kadar bekleyebilir? Sezon sonunda ne olur? | O | AÇIK | — |

---

## Özet

| Konu | Belirsizlik sayısı | Yüksek öncelikli |
|---|---|---|
| A. Teslimat ve kantar | 7 | 5 |
| B. Kalite | 4 | 3 |
| C. Günlük fiyat | 5 | 3 |
| D. Avans ve kesintiler | 5 | 5 |
| E. Ödeme | 5 | 3 |
| F. Üretici kaydı | 3 | 1 |
| G. Depo stoku | 3 | 0 |
| H. Raporlama, kullanıcılar, kalite | 5 | 2 |
| I. Durum makinesinden çıkanlar | 3 | 1 |
| **Toplam** | **40** | **23** |

**Açık:** 40 · **Karara bağlanan:** 0

## Değişiklik geçmişi

| Tarih | Değişiklik |
|---|---|
| 2026-12-07 | İlk taslak, hocanın proje tanımından (H3-S24) çıkarıldı. |
| 2026-12-07 | B-38 … B-40 eklendi: teslimat durum makinesinin "?" hücreleri ve eksik geçiş avı (Hafta 6). |
