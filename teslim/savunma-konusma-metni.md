# Sözlü Savunma — Konuşma Metni ve Kopya Kâğıdı

> Savunma ~10 dakika: **3 dk sunum** (sen konuşursun) · **4 dk bireysel sorular** · **3 dk canlı değişiklik** (hoca yeni bir kural söyler, neleri etkilediğini anlatırsın).
> Ölçülen üç şey: sistemi gerçek dünyayla eşleştirebiliyor musun, kararlarının gerekçesini biliyor musun, değişikliğe yapıya uygun cevap verebiliyor musun.
> **Altın kural:** Bilmediğin bir şeyi uydurma. "Bunu spesifikasyonda şu yüzden açık bıraktım, müşteriye sorulacak" demek tam puanlık bir cevaptır.

---

## 0. Projeyi 5 dakikada kafana yerleştir

**Sistem ne yapıyor?** Bir kooperatif Siirt fıstığı alıyor. Akış şöyle:

```
Üretici kaydı → Tartım (brüt − dara = net) → Günlük fiyat → Kalite sınıfı (1., 2., 3. ya da RET)
      → değer = net kg × o sınıfın fiyatı → Ödeme (değer − %2 kesinti − avans düşümü)
Avans: üreticiye önceden verilen borç; ödemelerden düşülür.
```

**Ezberlenecek kurallar:**

| Kural | Değer | Nereden? |
|---|---|---|
| Kesinti | Değerin %2'si, kuruşa yuvarlanır | V-10, ADR-006 |
| Hak ediş | Değer − kesinti | V-12, S-06 |
| Düşülen avans | min(açık avans, hak ediş) | S-06 |
| Ödenecek | Hak ediş − düşülen; **asla eksi olmaz** | INV-03 |
| Avans sınırı | Bir üreticinin açık avansı en fazla 50.000,00 TL | V-11, AC-18 |
| Yuvarlama | Kuruşa, yarım yukarı (0,005 → 0,01) | ADR-006 |
| Ağırlık | 0,1 kg hassasiyet | V-05, M-12 |
| Gün | Türkiye saatiyle 00:00:00–23:59:59 | V-04 |
| Fiyat hangi anda geçerli? | Tartım anı (varsayım, müşteriye sorulacak) | V-01, ADR-005 |
| Teslimat durumları | TARTILDI → SINIFLANDIRILDI → ODENDI; ya da REDDEDILDI | DM-1 |

**Örnek hesap (karar tablosundan, ezberle):** 12,5 kg 1. sınıf × 400 TL = **5.000,00** değer → kesinti **100,00** → hak ediş **4.900,00**. Açık avans 1.000 ise düşülen 1.000, ödenecek **3.900,00**. Açık avans 10.000 ise düşülen 4.900, ödenecek **0,00**, kalan avans **5.100,00** sonraki teslimata devreder.

**Sayılar:** 40 belirsizlik · 19 varsayım · 8 kullanım senaryosu · 28 kabul kriteri · 11 değişmez · 12 modül · 8 karar kaydı (ADR) · 168 kabul testi (159 geçiyor, 9'u müşteri kararı bekliyor) · mutasyon %84,7 (eşdeğerler hariç %98,8) · kapsam %94.

**Kim ne yaptı?** Spesifikasyonu, testleri, kararları ve doğrulamayı ben yaptım. Ürün kodunu ayrı bir agent oturumu, benim hazırladığım bağlam paketiyle (spesifikasyon + sözleşme + testler) yazdı. Testleri koddan **önce** yazdım ve agent'ın test dosyalarına dokunmadığını SHA-256 özetleriyle denetledim.

---

## 1. Üç dakikalık sunum (sesli oku, ~400 kelime)

> Parantez içindeki süreler yaklaşık. Yavaş ve net konuş; acele etme.

**[0:00 – 0:25] Giriş**

"Projem, bir kooperatifin Siirt fıstığı alımını ve üreticiye ödemesini yöneten bir sistem. Üretici ürününü getiriyor, tartılıyor, kalite sınıfı veriliyor, o günün fiyatıyla değeri hesaplanıyor ve kesinti ile avans düşülerek ödeniyor. Yani para hesaplayan bir sistem. Bu sistemde en pahalı hata yanlış ödeme ya da aynı teslimatı iki kez ödemek. Bu yüzden size en önemli iki kararımı ve bana en çok şey öğreten hatamı anlatacağım."

**[0:25 – 1:15] Birinci karar: Ödeme bölünmez (ADR-004)**

"Bir ödeme dört şeyi birlikte değiştiriyor: ödeme kaydı, avans düşümü, teslimatın durumu ve üreticinin açık avansı. Bunlardan yarısı yazılıp yarısı yazılmazsa para kaybolur. Bu yüzden ödemeyi tek bir veritabanı işleminde yaptım: ya hepsi olur ya hiçbiri. Aynı anda iki ödeme isteği gelirse diye yazma kilidi kullandım. İkinci savunma olarak veritabanında 'bir teslimata tek ödeme' kısıtı var. Aynı istek iki kez gelirse, örneğin ağ koptuğu için, sistem ikinci isteği yeni ödeme saymıyor, ilk cevabı geri veriyor.
Bunun çalıştığını nasıl bildiğimi de söyleyeyim: kilidi bilerek kaldırdım ve eşzamanlılık testim bu hatayı beş denemeden birinde yakaladı. Bu bana eşzamanlılık testlerinin neden tekrarlı koşulması gerektiğini gösterdi."

**[1:15 – 2:05] İkinci karar: Para asla kayan nokta değil (ADR-006)**

"Bilgisayarda 0,1 ile 0,2'nin toplamı tam 0,3 etmez. Para hesabında bu kuruş farkları demek. Bu yüzden sistemde hiçbir yerde float yok: tutarlar ondalık tiple tutuluyor, kesinti kuruşa yarım yukarı yuvarlanıyor ve arayüzde tutarlar sayı olarak değil, iki basamaklı metin olarak taşınıyor.
Burada testlerim de bir şey öğretti: ilk yuvarlama testim, float kullanan hatalı bir sürümü yakalayamıyordu. Bunu fark edince 10,1 kilo çarpı 300,45 lira örneğini ekledim. Doğru sonuç 3.034,55; float kullanan sürüm burada bir kuruş şaşıyor ve test onu yakalıyor."

**[2:05 – 2:50] En çok şey öğreten hata: "Hep tek avans"**

"Ödeme kuralları için bir karar tablosu yazmıştım. Sınırları dikkatle denedim: avans sıfır, hak edişten az, tam hak ediş kadar, bir kuruş fazlası. Kapsam ölçümü o satırlarda yüzde yüz gösteriyordu.
Ama mutasyon analizi yaptığımda bir hatalı sürüm yaşadı: üreticinin iki ayrı avansı varken, kalan hak edişi azaltmak yerine artırıyordu. Sonuçta üreticiye eksi para ödenecekti. Bütün testlerimde tek avans vardı; 'kaç avans var' sorusunu hiç bir denklik sınıfı olarak düşünmemiştim.
Buradan öğrendiğim: kapsam hangi satırın çalıştığını söyler, sonucun doğru olup olmadığını söylemez. Artık sayılabilen her şey için sıfır, bir ve çok durumlarını ayrı ayrı deniyorum."

**[2:50 – 3:00] Kapanış**

"Kendi geliştirmemde bulduğum on dokuz hatanın hiçbiri üründen gelmedi; hepsi spesifikasyonda ya da testlerdeydi. Bu bana zor kısmın kodu yazdırmak değil, ne istediğimizi doğru yazmak ve bunu sınamak olduğunu gösterdi. Teşekkür ederim."

---

## 2. Bireysel sorular — kısa cevaplar

> Cevabı kısa ver, sonra kanıtı söyle ("şu belgede, şu testte"). Hoca daha fazlasını isterse açarsın.

**Spesifikasyon**

1. **En önemli belirsizlik neydi?**
   "Fiyatın hangi anda geçerli olduğu. Tartım anı mı, sınıflandırma anı mı, ödeme anı mı? Problem tanımı söylemiyor. Tartım anını varsaydım (V-01), çünkü üretici fiyatı kantarda görüyor. Ama bu müşteri kararı; o yüzden ADR-005 hâlâ 'Önerildi' durumunda ve fiyatın tam değiştiği saniyeyi sınayan test atlanıyor."

2. **Gün içinde fiyat girilmeden tartım yapılırsa?**
   "Teslimat fiyatsız kaydedilir. O gün fiyat girildiğinde fiyat o teslimata bağlanır ve bir daha değişmez (INV-09)."

3. **Bir değişmez söyle, nasıl sınadın?**
   "INV-03: ödenecek tutar asla eksi olamaz. Hypothesis kütüphanesiyle rastgele işlem dizileri üretiyorum (kayıt, tartım, avans, ödeme…) ve her adımdan sonra bütün değişmezleri denetliyorum."

4. **Kabul kriteri nasıl yazdın?**
   "Verilen–Olduğunda–O zaman biçiminde. Örneğin AC-18: açık avansı 40.000 olan üreticiye 10.000 verilirse kabul (tam sınır 50.000), 10.000,01 verilirse AVANS_SINIRI_ASILDI hatası ve açık avans değişmez."

**Durum makinesi**

5. **Ödenmiş teslimata ne olur?**
   "ODENDI son durum. Düzeltme, yeniden sınıflandırma ve ikinci ödeme reddedilir. Durum tablosunun her hücresi için bir test var; 7 hücrede '?' var, onlar müşteri kararı bekliyor ve testleri atlanıyor."

6. **RET alan teslimat?**
   "REDDEDILDI durumuna geçer, değeri yoktur, stoka girmez, ödenemez."

**Testler**

7. **Testlerin yanlış bir sistemi yakalayabiliyor mu? Nasıl biliyorsun?**
   "Mutasyon analiziyle. Koda bilerek 100 küçük hata koydum. %84,7'sini testlerim yakaladı. Yaşayan 15 hatanın 13'ü eşdeğer, yani dışarıdan hiçbir fark yaratmıyor; 1'i hiç çağrılmayan ölü kod; 1'i arayüzden görünmeyen bir iç durum. Bunları çıkarınca oran %98,8."

8. **Neden %100 yapmadın?**
   "Eşdeğer mutantları öldürmek için koda bakıp test yazmam gerekirdi. O zaman test spesifikasyondan değil koddan türemiş olur. Bu Goodhart yasası: ölçü hedef olunca ölçü olmaktan çıkar. Hedefim %100 değil, yaşayan her mutantın nedenini bilmekti."

9. **Kapsam ile mutasyon farkı?**
   "Kapsam 'hangi satır çalıştı' der. Mutasyon 'o satır yanlış olsaydı fark eder miydim' der. %92,5 kapsamda 28 mutant yaşıyordu."

10. **Test bağımsızlığını nasıl korudun?**
    "Testleri koddan önce spesifikasyondan yazdım. Kodu ayrı bir agent yazdı ve test dosyalarına dokunması yasaktı; dosyaların SHA-256 özetlerini önce ve sonra karşılaştırdım. Dürüst olmam gereken bir nokta: hata önceliği ve boş alan kuralı testlerini kodu gördükten sonra yazdım. Onları bağımsız test değil, regresyon testi sayıyorum ve bunu belgeye yazdım."

**Kararlar (ADR)**

11. **Neden mikro servis değil?**
    "Tek kooperatif, tek kantar. Mikro serviste ödeme birden çok servise dağılırdı ve 'ya hep ya hiç' kuralını korumak çok zorlaşırdı. İçi hexagonal, yani iş kuralları merkezde, veritabanı ve HTTP kenarda olan tek bir program seçtim (ADR-001)."

12. **Neden Python + FastAPI?**
    "Tek başıma çalıştığım ve her satırı savunmada açıklamam gerektiği için en okunur dili seçtim. Ondalık tip dilin içinde, test araçları güçlü. Bedeli: tip hataları çalışma anında çıkıyor; bunu testlerle ve mutasyonla telafi ettim (ADR-002)."

13. **Arayüz sözleşmesi elinde yoktu, nasıl geliştirdin?**
    "Kendi taslak sözleşmemi yazdım ve bunu bir karar olarak kaydettim (ADR-008). Sözleşmenin biçimini tek iki dosyada sakladım: sunucuda arayüz katmanı, testlerde sürücü katmanı. Gerçek sözleşme gelince yalnızca o ikisi değişir; testlerin beklenen değerleri değişmez."

**Hata kaynağı analizi ve CI**

14. **Hataların çoğu nereden geldi?**
    "Kendi bulduğum 19 hatanın %42'si test paketimin eksiğiydi, %37'si spesifikasyon hatası, %16'sı agent davranışı, %5'i sorulmamış soru. Ürün hatası sıfır."

15. **Agent bir test dosyasını değiştirirse ne olur?**
    "Doğrulama hattı kırmızı olur. İki katman var: test dosyalarının SHA-256 özetleri ve GitHub'da 'test-degisikligi-onaylandi' etiketi. Bunu gerçek bir PR ile denedim: onaysız değişiklikte iki kapı da kırmızı oldu; yalnızca etiket koyunca özet kapısı hâlâ kırmızıydı; etiket ve özet yenilemesiyle yeşile döndü."

16. **Agent hangi paketleri kurdu, gerçek mi?**
    "Ürün için yalnızca fastapi, uvicorn ve pydantic. Hepsini denetledim ve doğrulanmış paket listesine yazdım. Listede olmayan bir paket eklenirse hat kırmızı oluyor; 'fastapii' gibi uydurma bir adla denedim, yakaladı."

17. **Kişisel veri (KVKK)?**
    "TC, ad ve telefon kişisel veri. Veritabanı dosyası depoya girmiyor, hiçbir cevapta TC dönmüyor, test verileri sentetik. Bir açık buldum: taslak sözleşmede üretici TC ile URL'den sorgulanıyor ve TC sunucu kayıtlarına düşüyor. Çözüm önerim, sorguyu istek gövdesine taşımak."

---

## 3. Canlı değişiklik (3 dk) — cevap kalıbı

Hoca küçük bir kural söyleyecek. **Her seferinde bu altı adımı sırayla söyle:**

1. **Belirsizlik:** "Önce bu cümlede iki anlama gelebilecek yeri sorarım…"
2. **Spesifikasyon:** "Şu varsayım, şu kabul kriteri, şu değişmez, şu durum makinesi hücresi etkilenir…"
3. **Modül:** "Bu kural şu modülde gizli; değişen modül sayısı şu…"
4. **Sözleşme:** "Yeni bir hata kodu ya da alan gerekir mi? Eski istemciler bozulur mu?"
5. **Testler:** "Önce yeni testleri yazarım, kırmızı görürüm. Bazı eski testlerin beklenen değeri değil, yalnızca kurulumu değişir…"
6. **Karar ve sıra:** "Gerekirse bir ADR yazarım. Sıra: spesifikasyon → testler (kırmızı) → ürün → bütün eski testler hâlâ geçiyor mu?"

### Örnek A: "Aynı üretici aynı gün en fazla iki teslimat yapabilir"

"Önce belirsizlik: reddedilen teslimat sayılır mı? Düzeltme yeni teslimat mı? 'Gün'ü zaten Türkiye saatiyle 00:00–23:59 olarak tanımlamıştım (V-04).
Spesifikasyon: tartım işleminin ön koşuluna 'o gün ikiden az teslimatı olmalı' eklenir; yeni bir kabul kriteri yazılır. Sınır testleri: ikinci teslimat kabul, üçüncü red; 23:59:59'da ikinci, ertesi gün 00:00:00'da ilk teslimat kabul.
Durum makinesi değişmez, yeni durum yok.
Modül: yalnızca teslimat modülü, artı depoya 'bu üreticinin bugünkü teslimat sayısı' sorgusu. Gün hesabı zaten takvim modülünde olduğu için orası değişmez.
Sözleşme: yeni bir 409 hata kodu, örneğin GUNLUK_TESLIMAT_SINIRI.
Testler: aynı üreticiye döngüyle çok teslimat yapan dört testin kurulumu değişir, beklenen değerleri değişmez.
Sıra: önce spesifikasyon ve kırmızı testler, sonra ürün, sonra bütün eski testler."

### Örnek B: "Avans, teslimat değerinin %40'ını geçemez"

"Belirsizlik: hangi teslimatların değeri? Ödenmemiş ve sınıflandırılmış olanlar mı? Henüz teslimatı olmayan üreticiye avans verilebilecek mi? Ödeme yapıldıkça teminat azalır; açık avans teminatı aşarsa ne olur?
Spesifikasyon: avans sınırı varsayımı (V-11) ve INV-04 değişir; AC-17 ve AC-18 yeniden yazılır.
Modül: iki modül. Avans modülü, artı teslimat modülüne bir sorgu. Bu, Hafta 7'deki tahminimle aynı.
Testler: en büyük etki kurulumda. Testlerimin çoğu avansı teslimatsız veriyor; onlara bir teminat teslimatı eklenmesi gerekir. Sınır testi: tam %40 kabul, %40 artı bir kuruş red."

> Bu iki provanın ayrıntısı: `docs/20-savunma-hazirligi.md` §3, `docs/17-degisiklik-talebi.md` §2.

---

## 4. Zor sorular ve tuzaklar

- **"Kodu sen mi yazdın?"** → "Ürün kodunu, benim spesifikasyonum ve testlerimle bir agent yazdı. Ben bağlam paketini hazırladım, para ve bölünmezlik kurallarını satır satır inceledim, bağımsız test koşusu ve mutasyonla doğruladım. Kodun her parçasını açıklayabilirim; hangi modülü sormak istersiniz?"
- **"Testlerini koda göre ayarladın mı?"** → "Hayır. Hiçbir testin beklenen değerini koda göre değiştirmedim. İki kural grubunu kodu gördükten sonra yazdım ve onları açıkça regresyon testi olarak işaretledim."
- **"9 test neden atlanıyor? Kandırma değil mi?"** → "Hepsi müşteri kararı bekleyen '?' hücreleri. Hat, atlanan sayının 9'u geçmesine izin vermiyor; yani yeni bir test sessizce atlanırsa hat kırmızı olur."
- **"Mutasyon aracını neden kendin yazdın?"** → "mutmut Windows'ta çalışmıyor ve testleri aynı süreçte koşuyor. Benim testlerim kara kutu, sunucuya HTTP ile bağlanıyor. Bu yüzden her mutantı kendi sunucusunda deneyen küçük bir betik yazdım."
- **"Gizli testlerden biri kalırsa ne yaparsın?"** → "O girdiye özel kod yazmam, çünkü kalan gizli testlerde kaybettirir. Önce spesifikasyona dönerim: hangi soruyu sormadım, hangi sınırı kaçırdım? Genel kuralı düzeltirim. Hatayı beş sınıftan birine koyup rapora yazarım."

---

## 5. Kavram sözlüğü (tek cümlelik)

| Kavram | Tek cümle |
|---|---|
| Belirsizlik kaydı | Problem tanımında iki anlama gelebilen her cümle, olası yorumları ve müşteriye sorusuyla |
| Çalışma varsayımı | Müşteri cevap verene kadar geçerli saydığım karar (V-xx) |
| Kabul kriteri | Verilen–Olduğunda–O zaman biçiminde, sınır değerli, test edilebilir gereksinim |
| Değişmez (invariant) | Her işlemden sonra doğru kalması gereken kural (ödenecek ≥ 0 gibi) |
| Durum makinesi | Hangi durumda hangi işleme izin verildiğinin tablosu |
| Parnas / bilgi gizleme | Her modül değişmesi muhtemel bir kararı saklar; karar değişince yalnızca o modül değişir |
| Hexagonal mimari | İş kuralları merkezde; veritabanı, HTTP, saat gibi dış dünya kenarda, portlar üzerinden |
| ADR | Bir kararın bağlamı, seçenekleri, gerekçesi ve sonuçlarıyla kaydı |
| Hyrum yasası | Dışarıdan gözlenen her davranışa birileri güvenir; o yüzden sözleşmeye yazılmalı |
| Denklik sınıfı / sınır değeri | Aynı davranan girdileri grupla, her grubun kenarını dene |
| Kara kutu testi | Sistemi yalnızca arayüzünden, kodunu bilmeden sınamak |
| Özellik tabanlı test | Rastgele çok sayıda girdi üretip bir kuralın hep sağlandığını denetlemek (Hypothesis) |
| Kapsam | Testlerin hangi satırları çalıştırdığı |
| Mutasyon testi | Koda bilerek küçük hatalar koyup testlerin bunları yakalayıp yakalamadığını ölçmek |
| Eşdeğer mutant | Kodu değiştiren ama dışarıdan hiçbir fark yaratmayan mutant; testle öldürülemez |
| Goodhart yasası | Bir ölçü hedef hâline gelince iyi bir ölçü olmaktan çıkar |
| İdempotens | Aynı isteğin iki kez gelmesinin bir kez gelmesiyle aynı sonucu vermesi (istekKimligi) |
| CI / doğrulama hattı | Her değişiklikte testlerin ve kapıların kendiliğinden koşması |
| Slopsquatting | LLM'in uydurduğu paket adını bir saldırganın gerçekten yayımlaması riski |
