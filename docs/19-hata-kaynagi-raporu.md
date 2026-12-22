# Hata Kaynağı Analizi Raporu (Hafta 13–14)

> ⚠️ **Gizli testler henüz açılmadı** (hoca üçte birini H13'te açıyor). Bu dosyada iki şey var:
> **(1)** hocanın şablonu (H14-S23), gizli testler açılınca doldurulacak; **(2)** aynı şablonla, geliştirme sırasında **kendi** yakaladığımız 20 hatanın **prova** analizi. Prova, gerçek raporun yerini tutmaz ama sınıflandırmayı ve kanıt zincirini şimdiden kurar.
>
> Kurallar (H14-S23, H12): kişi adı kök neden olarak yazılmaz; "agent yaptı" tek başına bir sınıf değildir, **neden yakalanmadığı** da yazılır. En fazla 4–5 sayfa.

## 1. Şablon (her başarısız gizli test için bir satır)

| Alan | Ne yazılır? |
|---|---|
| Test | Başarısız olan gizli testin kimliği ve kısa tanımı |
| Beklenen ve gözlenen | Spesifikasyona göre ne olmalıydı, ürün ne yaptı? |
| Sınıf | (1) Sorulmamış soru · (2) Spesifikasyon hatası · (3) Test paketimizin eksikliği · (4) Ürün hatası · (5) Agent davranışı ve neden yakalanmadığı |
| Kanıt | Belirsizlik kaydı, kabul kriteri, karar kaydı ya da hat kaydından ilgili parça |
| Ders | Bir daha nasıl önlenirdi? Hangi hafta, hangi araç? |

**Gizli test açılınca izlenecek yol (H13-S26):** Kodu açılan teste göre "ayarlamak" yok (Goodhart: kalan gizli testlerde kaybettirir). Önce spesifikasyona dönülür: hangi soruyu sormadık, hangi sınırı kaçırdık? Genel kural düzeltilir, önce spesifikasyon ve test, sonra ürün ([17](17-degisiklik-talebi.md) §3 ile aynı sıra), hat ([18](18-ci-hatti.md)) yeşile dönmeden bitmiş sayılmaz.

### 1.1 Gerçek gizli testler (H13'te doldurulacak)

| No | Test | Beklenen / gözlenen | Sınıf | Kanıt | Ders |
|---|---|---|---|---|---|
| G-01 | | | | | |

---

## 2. Prova: geliştirme sırasında yakalanan 20 hata

Kaynak: [16](16-gelistirme-gunlugu.md) §2 (geliştirme turu bulguları B-G1…B-G7) ve §7 (Hafta 11 mutasyon analizi). Mutasyon bulgularında "hata", **test paketimizin yanlış bir sistemi fark edemediği** durumdur. Bu, %20'lik "hatalı sürümleri yakalama" notunun doğrudan provasıdır.

| No | Hata | Sınıf | Kanıt | Neden o anda yakalanmadı? | Ders (hafta, araç) |
|---|---|---|---|---|---|
| P-01 | Gerekçesiz düzeltme: S-07 `GEREKCE_EKSIK`, sözleşme `ZORUNLU_ALAN_EKSIK` diyor (B-G1) | (2) Spesifikasyon hatası | docs/09 S-07; docs/12 §4 | İki belge ayrı haftalarda yazıldı, çapraz okunmadı | Hata kodlarının **tek** listesi (H9, sözleşme); izlenebilirlik tablosu |
| P-02 | Hata önceliği tanımsız: 422 mi 409 mu? (B-G2) | (2) Spesifikasyon hatası (eksiklik) | Agent raporu | Örnekler hep tek hatalı girdiyle yazıldı | Karar tablosuna "iki hata birden" satırı (H10) |
| P-03 | "Oluşturma 201" kuralı ile `PUT /fiyatlar` 200 çelişkisi (B-G3) | (2) Spesifikasyon hatası | docs/12 §4 | Genel kural yazılırken uç noktalar tek tek denetlenmedi | Sözleşme tablosunu genel kurala karşı satır satır oku (H9) |
| P-04 | Geçersiz sınıf, geçersiz tarih için hata kodu yok (B-G4) | (2) Spesifikasyon hatası | Agent raporu | Denklik sınıflarında "geçersiz biçim" sınıfı unutuldu | Her girdi alanı için geçerli / geçersiz / boş üçlüsü (H10) |
| P-05 | "Listelerde TC maskeli" kararı boşa düştü (B-G5) | (2) Spesifikasyon hatası (gereksiz karar) | Hyrum tablosu | Karar, cevap alanları belirlenmeden verildi | Önce sözleşme alanları, sonra gizlilik kararı (H9) |
| P-06 | Düzeltmeyi kimin yaptığı bilinmiyor; kimlik/rol sözleşmede yok (B-G6) | (1) Sorulmamış soru | AC-26 "düzelten kişi görünür"; docs/12 §4 madde 2 | Rol ve oturum açma "kapsam dışı" sayıldı, ama AC-26 buna dayanıyor | Her AC'deki özne için "bu kişiyi sistem nereden biliyor?" sorusu (H4) |
| P-07 | Agent, sözleşmede olmayan `kullanici` alanını kendisi ekledi | (5) Agent davranışı | docs/12 §4 madde 2 | **Yakalandı:** insan onay noktasında (sözleşme değişikliği) fark edildi | Bağlam paketinde "sözleşmeye alan ekleme, boşluğu bildir" kuralı (H10, H13) |
| P-08 | Paylaşılan sunucuda iki koşu birbirinin verisini sildi; değişmez testi rastgele kaldı (B-G7) | (3) Test paketimizin eksikliği (ortam) | Hypothesis FlakyFailure; docs/16 §2 | Testler tek koşu için tasarlanmıştı | Her koşuya kendi sunucusu (`kabul_kos.py`, H12) |
| P-09 | Eşzamanlı aynı TC kaydının testi yoktu | (3) Test paketimizin eksikliği | INV-10; docs/16 §5 | Değişmezler sıralı denendi | Eşzamanlılık testleri, tekrarlı (H6, H10) — `test_eszamanlilik.py` |
| P-10 | Birden çok açık avans hiç denenmemişti; mahsupta kalan hak ediş azalacağına artan mutant yaşadı (#20) | (3) Test paketimizin eksikliği | S-06; mutasyon raporu #20 | Karar tablosu sınırları sınıyordu ama hep **tek** avansla. "Kaç avans?" denklik sınıfı yoktu; kapsam %100'dü | Sayılabilir her şey için 0 / 1 / çok (H10); mutasyon (H11) |
| P-11 | Türkiye saat dilimi +3 → +4 fark edilmiyordu (#63) | (3) Test paketimizin eksikliği | V-04; mutant #63 | Bütün testler gündüz saatlerindeydi | Zaman sınırlarında gece yarısı ve UTC yazımı (H5, H10) |
| P-12 | Fiyat okuma (`GET /fiyatlar`) yalnızca başarısız durumda çağrılıyordu (#24, #25, #30) | (3) Test paketimizin eksikliği | Sözleşme satırı; mutantlar | Okuma uç noktası yalnızca "kaydedilmedi mi?" denetimi için kullanıldı | Her uç noktanın en az bir **başarılı** testi (H9 katalog) |
| P-13 | Boş ad / telefon hiç denenmemişti (#90, #91) | (3) Test paketimizin eksikliği | S-01 ön koşulu | AC-03 yalnızca TC biçimini sınıyordu | S-xx ön koşullarının her maddesi için bir test (H6) |
| P-14 | Kayıtsız üretici numarası hiç denenmemişti; mutantta 500 hatası (#94) | (3) Test paketimizin eksikliği | Sözleşme 404 kuralı | Yoldaki kaynak yok durumu yalnızca teslimat için denendi | 404 → 422 → 409 önceliğinin her uç noktada denenmesi (H10) |
| P-15 | Saat kancası bozulunca testler sessizce **atlanıyordu** (#61, #62) | (3) Test paketimizin eksikliği (altyapı) | conftest.py; mutantlar | "Kanca yoksa atla" doğru bir kuraldı ama kendi sunucumuzda hatayı gizledi | `FISTIK_KANCALAR_ZORUNLU=1` + hatta atlama kapısı (H11, H12) |
| P-16 | Boş tutar / ağırlık / sınıfın hata kodu spesifikasyonda yoktu (#3, #35, #66) | (2) Spesifikasyon hatası (eksiklik) | docs/16 §7.4-D, §7.7 | Hata kodları alan alan yazıldı, genel kural yoktu | "Boş alan kuralı" (docs/12 §4) |
| P-17 | `takvim.ayni_gun()` ölü kod (#58) | (5) Agent davranışı | Kapsam %80; mutant #58 | Kod incelemesi para kurallarına odaklandı; ölü kod para riski taşımıyordu | Kapsam raporunda %90 altı dosyaya bakmak (H11) |
| P-18 | `fiyat_bagla()` dönüş değeri hiç kullanılmıyor (#73, #81) | (5) Agent davranışı | Mutantlar #73, #81 | Aynı | Aynı |
| P-19 | DM-2 avans durumu (`KISMEN_MAHSUP`) dışarıdan görünmüyor (#8) | (2) Spesifikasyon hatası (sözleşmede eksik alan) | DM-2; mutant #8 | Durum makinesi yazıldı ama sözleşmeye bir okuma uç noktası eklenmedi | Her durum makinesinin durumu sözleşmeden okunabilmeli (H6 → H9) |
| P-20 | Ürün hatası | (4) Ürün hatası | — | **Bu ana kadar ürün hatası bulunmadı:** bulunan her sorun spesifikasyonda ya da testlerdeydi | — |

### 2.1 Sınıflara göre dağılım (prova)

| Sınıf | Sayı | Pay |
|---|---|---|
| (1) Sorulmamış soru | 1 | %5 |
| (2) Spesifikasyon hatası | 7 | %37 |
| (3) Test paketimizin eksikliği | 8 | %42 |
| (4) Ürün hatası | 0 | %0 |
| (5) Agent davranışı | 3 | %16 |
| **Toplam** | **19** | |

(P-20 bir hata değil, "bulunmadı" kaydıdır; toplama katılmadı.)

**Yorum:** Hataların **%79'u spesifikasyondan ya da doğrulamadan** geldi, **%0'ı üründen**. Bu, dönemin tezini kendi projemizde doğruluyor: agent'ın yazdığı kod spesifikasyonu ve testleri izledi; zayıf halka, ne istediğimizi yazmak ve bunu sınamaktı. Gizli testlerde de en çok (1) sorulmamış soru sınıfını bekliyoruz, çünkü müşteri cevapları elimizde değil ve 9 test bu yüzden kasıtlı olarak atlanıyor.
