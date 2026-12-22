# Projede bulunan 50 hata (2026-12-22)

**Nasıl bulundu:** Çekirdek, HTTP arayüzü, yönetim paneli, tarayıcı kodu ve doğrulama hattı satır satır okundu. Davranış hataları geçici veritabanlarında, kopya klasörde ya da gerçek tarayıcıda çalıştırılarak görüldü; "belgeye aykırı" olanlar kod ile belge karşılaştırılarak bulundu. Kod değiştirilmedi, gerçek veriye dokunulmadı.

**Önem:** 🔴 yanlış para, yanlış belge ya da güvenlik · 🟠 yanlış ya da eksik bilgi · 🟡 küçük

Kısaltmalar: `sunucu.py`, `kullanicilar.py`, `gorunum.py`, `uygulama.js` → `otomasyon/`; diğerleri → `src/fistik/merkez/`.

## A. Para ve kayıt bütünlüğü

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 1 | 🔴 | Binlik nokta ondalık sayılıyor | Avans kutusuna `5.000` → **5,00 TL** avans. Fiyata `1.200` → 1,20 TL. Ağırlığa `1.200` → 1,2 kg. Uyarı yok | 5.000 TL sayılmalı ya da reddedilmeli | `uygulama.js:20` |
| 2 | 🔴 | Onaylanan tutarla ödenen tutar farklı olabiliyor | Ekranda değer 40.000 TL iken başka biri tartımı düzeltti → onay geçti, 3.920 TL ödendi | Tutar değiştiyse ödeme durmalı, yeni döküm gösterilmeli | `odeme.py:36`, `uygulama.js:597` |
| 3 | 🔴 | Ödeme dökümü onaydan önce gösterilmiyor | Onay penceresinde yalnızca net ve değer var; kesinti, avans ve ödenecek tutar ödemeden sonra görünüyor | UC-06 adım 2: önce döküm, sonra onay | `uygulama.js:597` |
| 4 | 🔴 | Aynı istek kimliği, farklı tutar sessizce kabul ediliyor | `k` ile 1.000 TL, sonra `k` ile 9.000 TL → ikincisi de "başarılı", ama avans hâlâ 1.000 TL | Farklı içerikte çakışma hatası | `avans.py:73` |
| 5 | 🔴 | Günlüğe verilmemiş avans yazılıyor | 4'teki istekten sonra işlem günlüğünde "9.000,00 TL" avans satırı var | Günlük, gerçekleşen kaydı yazmalı | `sunucu.py:356` |
| 6 | 🟠 | Tekrarlanan ödeme isteği günlüğe iki kez yazılıyor | Aynı kimlikle iki istek → bir ödeme, iki "Ödeme" satırı | Tek satır | `sunucu.py:333` |
| 7 | 🟠 | Tartımda tekrar gönderim koruması yok | Aynı tartım isteği iki kez → iki teslimat | Avans ve ödemedeki gibi istek kimliği | `kullanim.py:47` |
| 8 | 🔴 | İşlem yapılıyor ama kullanıcıya hata dönüyor | Günlük yazılamayınca ödeme isteği 500 verdi, teslimat yine de "Ödendi" oldu | Günlük hatası ödeme sonucunu gizlememeli | `sunucu.py:332-333` |
| 9 | 🔴 | Eski makbuz yeni kesinti oranını gösteriyor | %2 ile ödendi, oran %5 yapıldı → eski makbuz "Kesinti (%5) − 800,00 TL" yazdı (800, %2'nin tutarı) | Oran ödeme kaydında saklanmalı | `sunucu.py:439`, `uygulama.js:528` |
| 10 | 🟠 | Geçmiş güne sonradan girilen fiyat, uygulanmış fiyatla çelişiyor | İki gün önceki teslimat 400 TL ile bağlı; o güne bugün 500 girildi → günün fiyatı 500 görünüyor, teslimat 400'de. Uyarı yok | Uyarı ya da engel (UC-03 3b açık soru) | `fiyat.py:59` |

## B. Fiş ve makbuz

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 11 | 🔴 | Makbuzda "Ödemeyi yapan" yanlış | Muhasebe ödedi, makbuzu kantar görevlisi açtı → makbuzda kantar görevlisinin adı | Ödemeyi yapan kişi saklanmalı | `sunucu.py:456` |
| 12 | 🔴 | Fişte "Kantar görevlisi" yanlış | Kantar tarttı, muhasebe açtı → fişte muhasebecinin adı | Tartan kişi saklanmalı | `sunucu.py:425` |
| 13 | 🟠 | Düzeltilmiş tartımın fişinde iz yok | 100 kg, 90 kg'a düzeltildi → yeni fişte 90 kg var, düzeltme notu yok. Elde aynı numaralı iki farklı fiş kalıyor | "Düzeltildi" notu | `sunucu.py:404` |
| 14 | 🟡 | Sonradan bağlanan fiyat "tartım anında dondurulan" yazıyor | Fiyatsız tartıldı, fiyat sonra girildi → fişin başlığı yine "Tartım anında dondurulan" | Sonradan bağlandığı yazmalı | `sunucu.py:423` |
| 15 | 🟡 | Ödenmiş teslimatın fişi "ödeme sonra yapılır" diyor | Ödendi durumundaki fişte aynı dipnot duruyor | Dipnot duruma göre değişmeli | `sunucu.py:424` |

## C. Liste, arama ve rapor

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 16 | 🟠 | "Ödeme/Sınıf bekleyen" seçiliyken sınıf süzgeci çalışmıyor | Ödeme bekleyen + 3. sınıf → 1. sınıf teslimat da listelendi | İki süzgeç birlikte uygulanmalı | `sunucu.py:276-282` |
| 17 | 🟠 | Liste 1000 kayıtta sessizce kesiliyor | 1200 teslimat → liste ve alt toplam 1000, rapor 1200 | Uyarı ya da sayfalama | `sunucu.py:286` |
| 18 | 🟠 | 400 günden uzun raporda tablo toplamı tutmuyor | 600 günlük aralık: üstte 100 kg, günlük tablonun toplamı 30 kg | Aynı toplam ya da uyarı | `rapor.py:230` |
| 19 | 🟠 | Fiyatı olmayan ürün raporda 0,00 TL görünüyor | 100 kg 1. sınıf, fiyat yok → "1 teslimat, 100 kg, 0,00 TL" | "n teslimatın değeri belirsiz" | `rapor.py:223` |
| 20 | 🟠 | Türkçe harfle arama çalışmıyor | "ibrahim" → İbrahim Öztürk **bulunamadı**; "ışık" → IŞIK bulunamadı | Türkçe İ/i, I/ı eşlemesi | `gorunum.py:41` |
| 21 | 🟡 | Ters tarih aralığı iki yerde farklı | Başlangıç > bitiş: rapor yerlerini değiştirip sonuç veriyor, liste boş dönüyor | Tek davranış | `sunucu.py:376` |
| 22 | 🟡 | Çok eski tarih raporu çökertiyor | `bit=0001-01-05` → 500 | 422 `GECERSIZ_TARIH` | `sunucu.py:375` |
| 23 | 🟠 | Raporda tartım düzeltmeleri yok | Dönem raporunun hiçbir bölümünde düzeltme sayısı ya da izi yok | KS-06: düzeltmelerin %100'ü raporda görünmeli | `rapor.py:207` |
| 24 | 🟡 | Liste açılırken yeni üretici ve tartım gelirse 500 | İki okuma arasına kayıt sokuldu → 500 | Tek işlemde okunmalı | `sunucu.py:272` |
| 25 | 🟠 | Excel aktarımında formül çalıştırılabilir | Adı `=HYPERLINK(...)` olan üretici CSV'ye olduğu gibi yazılıyor | Baştaki `= + - @` etkisizleştirilmeli | `uygulama.js:253` |
| 26 | 🟡 | Sözleşmeye aykırı tarih kabul ediliyor | `PUT /api/fiyatlar/2026-W52-2` → 200; günlükte "-2.W5.2026" yazıyor | 422 `GECERSIZ_TARIH` (yalnızca YYYY-AA-GG) | `takvim.py:39` |

## D. Ekran davranışı

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 27 | 🟠 | Geç gelen cevap yeni sayfanın üstüne yazıyor | Ana sayfa yavaş yüklenirken Fiyatlar'a geçildi → adres Fiyatlar, içerik ana sayfa | Eski sayfanın cevabı atılmalı | `uygulama.js:232` |
| 28 | 🟠 | Aramada eski sonuç yeni sonucu eziyor | "zzz" yazılıp silindi; geç gelen cevap boş kutuya rağmen listeyi boşalttı | Son isteğin sonucu geçerli olmalı | `uygulama.js:493, 627` |
| 29 | 🟠 | Üretici seçici TC ile bulmuyor | Kutu "Ad, TC ya da üretici no" diyor; TC yazınca eşleşme yok, çünkü listede maskeli TC var | TC ile bulmalı ya da yazı düzeltilmeli | `uygulama.js:334` |
| 30 | 🟡 | Oturum düşünce açık pencere girişin üstünde kalıyor | Form açıkken oturum bitti → giriş ekranı geldi, pencere kapanmadı | Pencere kapanmalı | `uygulama.js:84` |
| 31 | 🟡 | Hangi alanın hatalı olduğu söylenmiyor | "Zorunlu bir alan boş bırakıldı", "Üç sınıfın da fiyatı girilmeli" | UC-01 2b ve UC-03 2a: alan ya da sınıf adı | `uygulama.js:35, 38` |
| 32 | 🟡 | Kayıtlı TC'de mevcut üretici gösterilmiyor | Yalnızca "zaten var" diyor | UC-01 2a: mevcut üretici gösterilmeli | `uygulama.js:41` |
| 33 | 🟡 | Avans sınırı aşılınca verilebilecek tutar söylenmiyor | Yalnızca "sınırı aşıyor" diyor | UC-05 2a: en yüksek tutar | `avans.py:79`, `uygulama.js:40` |

## E. Giriş, yetki ve KVKK

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 34 | 🔴 | Muhasebe, maskeli TC'nin tamamını bulabiliyor | Arama kutusuna rakam rakam yazarak 48 istekte tam TC çıktı | Maskeli gören rol TC ile arayamamalı | `sunucu.py:254` |
| 35 | 🔴 | 5 dakikalık kilit çok daha kısa sürebiliyor | 5 hata yaklaşık 5 dakikaya yayıldı → son hatadan 21 sn sonra giriş açıldı | Kilit son hatadan başlayıp 5 dakika sürmeli | `kullanicilar.py:172` |
| 36 | 🟠 | Şifre sıfırlamak kilidi açmıyor | Yönetici yeni şifre verdi, kullanıcı doğru şifreyle yine kilitli | Sıfırlama kilidi de açmalı | `kullanicilar.py:155` |
| 37 | 🟠 | "Mevcut şifre" denemesinde sınır yok | 30 yanlış deneme, kilit yok | Girişteki sınır burada da olmalı | `kullanicilar.py:210` |
| 38 | 🟠 | Yetkisiz denemeler kaydedilmiyor | Kantar fiyat girmeyi denedi → 403, günlükte iz yok | KS-05: "reddeder **ve denemeyi kaydeder**" | `sunucu.py:143` |
| 39 | 🟠 | Hatalı girişler günlüğe yazılmıyor | Yanlış şifre denemesi → günlükte iz yok | Kaydedilmeli | `sunucu.py:186` |
| 40 | 🟠 | Kalite uzmanı rolü yok | Sınıfı, tartan kişi (kantar) veriyor | V-18 ve UC-04: ayrı kalite uzmanı | `kullanicilar.py:22, 32` |
| 41 | 🟠 | Çekirdek API'de TC adreste ve kayıtta | `GET /ureticiler?tc=12345678901` erişim kaydına açık yazıldı | README komutuna `--no-access-log`; kalıcı çözüm `POST` (docs/18 §5'te biliniyor) | `README.md:84` |
| 42 | 🟡 | Kullanıcı adında "İ" reddediliyor | "İbrahim" → "harf, rakam… olmalı" hatası; "ibrahim" kabul | Türkçe küçük harfe çevirme | `kullanicilar.py:127` |

## F. Girdi denetimi ve eşzamanlılık

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 43 | 🟡 | Beklenmeyen veri türü 500 veriyor | `kullaniciAdi: ["a"]`, `rol: ["x"]`, `ureticiNo: [1]`, bozuk karakterli ad → 500 | 422 | `sunucu.py:98` |
| 44 | 🟡 | Metin olmayan ad kabul ediliyor | `ad: []`, `telefon: false` → adı "[]", telefonu "false" olan üretici | 422 | `kenar/api.py`, `_metin` |
| 45 | 🟠 | Bir yazma beklerken panelin tamamı duruyor | Veritabanı 3 sn kilitliyken ilgisiz `/api/ben` isteği de 3 sn bekledi (normali 0,06 sn) | Yazmalar iş parçacığında çalışmalı | `sunucu.py` içindeki `async` yazma uçları |

## G. Örnek veri, doğrulama hattı ve belgeler

| No | Önem | Hata | Denenen durum → sonuç | Olması gereken | Yer |
|---|---|---|---|---|---|
| 46 | 🟠 | Pazar günü üretilen örnek veride bugün boş | Tarih 20 Aralık Pazar yapıldı → bugün 0 teslimat, bekleyen 0, düzeltme 0 | Son gün atlanmamalı | `ornek_veri.py:64` |
| 47 | 🟡 | Örnek veride gelecekten tartım var | Saat 09:30'da üretildi → bugünün 5 tartımı da daha ileri saatte | Şu andan sonrası üretilmemeli | `ornek_veri.py:80` |
| 48 | 🔴 | Test dosyası kapısı yeni dosyayı görmüyor | `tests/conftest.py` eklendi → 40 ödeme testi devre dışı kaldı (168 → 128), kapı yine "19 dosya aynı" dedi | Kilit listesinde olmayan `conftest.py` de yakalanmalı, test sayısı düşünce hat kırmızı olmalı | `scripts/hat.py:111` |
| 49 | 🟠 | Hat, otomasyon klasörünü denetlemiyor | `sunucu.py` bozuldu → derleme aşaması "geçti" | Derleme `otomasyon/` klasörünü de kapsamalı, panelin testi olmalı | `scripts/hat.py:64` |
| 50 | 🟡 | Belgeler güncel değil | docs/18 ve 21 "51 birim testi" diyor (62 var); README "raporlar veritabanını salt okunur açarak" diyor (artık çekirdekten geliyor) | Belgeler güncellenmeli | `docs/18`, `docs/21`, `README.md:63` |

## Hata saymadıklarımız: müşteri kararı bekleyenler

- İlk girilen fiyat yanlışsa fiyatsız teslimatlara kalıcı bağlanıyor (INV-09, fiyat dondurma).
- 0,1 kg × 0,01 TL gibi uç bir değerde 0,00 TL ödeme yapılabiliyor.
- Ağırlık, fiyat ve fiyat tarihi için üst sınır yok.
- TC kontrol hanesi ve telefon biçimi denetlenmiyor (B-27).
