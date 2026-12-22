# Fıstık Alım Otomasyonu (web yönetim paneli)

Alım merkezinin günlük işini ekrandan yürütmek için kullanıcı girişli bir yönetim paneli:
tartım, kalite sınıfı, düzeltme, ödeme, avans, günlük fiyat, kayıt listeleri, raporlar ve
yazdırılabilir belgeler. Ödevin değerlendirme ölçütlerinden biri değildir; sistemi gerçek
kullanıma yakın biçimde göstermek içindir.

## Çalıştırma

| Ne için | Komut | Kısayol |
|---|---|---|
| Gerçek kullanım (boş veritabanı, ilk açılışta yönetici hesabı kurulur) | `.venv\Scripts\python.exe otomasyon\baslat.py` | `Otomasyon.bat` |
| Tanıtım ve savunma (30 günlük örnek veri, hazır kullanıcılar) | `.venv\Scripts\python.exe otomasyon\baslat.py --ornek` | `Otomasyon-Tanitim.bat` |

Tarayıcı kendiliğinden açılır: http://localhost:8000/. Başka bir kapı için `--port=8001` ekleyin.
Örnek veriyi baştan üretmek için `--ornek --yenile` kullanın.

Tanıtım modunun kullanıcıları (yalnızca örnek veritabanında vardır):

| Kullanıcı adı | Şifre | Rol |
|---|---|---|
| `yonetici` | `yonetici123` | Yönetici |
| `kantar` | `kantar123` | Kantar görevlisi |
| `muhasebe` | `muhasebe123` | Muhasebe |

Örnek veri ayrı dosyalara yazılır (`ornek_fistik.db`, `ornek_otomasyon.db`), gerçek veriye
(`fistik.db`, `otomasyon.db`) dokunmaz. Kişiler ve TC numaraları uydurmadır. Hiçbir `.db` dosyası
depoya gönderilmez (`.gitignore`).

## Ekranlar

- **Ana sayfa:** bugün tartılan kg ve ödenen TL, ödeme ve sınıf bekleyen teslimatlar, açık avans
  toplamı, son 14 günün alım ve ödeme grafikleri, bugünün fiyatları, depodaki stok. Bugün fiyat
  girilmediyse uyarı bandı çıkar.
- **Teslimatlar, Üreticiler, Ödemeler, Avanslar:** arama, tarih aralığı, durum ve sınıf süzgeci,
  alt satırda toplamlar, "Excel'e aktar" (CSV, Türkçe Excel'in açtığı `;` ayraçlı biçim).
- **Teslimat ayrıntısı:** süreç çizgisi (Tartıldı → Sınıflandırıldı → Ödendi), sınıf verme,
  tartım düzeltme (düzelten kişi oturumdan alınır), ödeme onayı ve hesap dökümü, düzeltme geçmişi.
- **Depo:** sınıf bazında giren, satılan ve kalan ürün, alış değeri, sınıf bekleyen ürün ve depoya
  giren teslimatlar. Çekirdeğin `stok_raporu` işlevinden gelir (docs/10 `stokRaporu`).
- **Alıcılar:** ürün satılan firma ve kişiler (ad, telefon), toplam alışları ve satış geçmişi. Satışta
  listeden seçilir; yeni alıcı satış penceresinden de eklenebilir.
- **Satışlar:** depodan satış (alıcı, sınıf, kg, TL/kg), arama ve toplamlar. Stoktan fazlası
  satılamaz; satış geri alınamaz (V-20, ADR-009).
- **Üretici ayrıntısı:** açık avans, toplam ürün ve ödeme; teslimat, ödeme ve avans sekmeleri.
- **Raporlar:** hazır aralıklar (bugün, son 7 gün, bu ay, son 30 gün) ya da elle tarih; günlük alım
  grafiği, sınıflara göre dağılım, ödeme dökümü, üretici ve gün tabloları.
- **Belgeler:** tartım fişi, ödeme makbuzu ve dönem raporu A4 yazdırılabilir sayfa olarak açılır
  ("Yazdır / PDF olarak kaydet").
- **Kullanıcılar ve İşlem günlüğü** (yalnızca yönetici): rol değiştirme, devre dışı bırakma,
  şifre sıfırlama; kim, ne zaman, hangi işlemi yaptı.

## Roller

| İşlem | Yönetici | Kantar görevlisi | Muhasebe |
|---|---|---|---|
| Kayıtları görüntüleme, fiş ve makbuz yazdırma | ✓ | ✓ | ✓ |
| Üretici kaydı | ✓ | ✓ | — |
| Tartım, sınıf verme, tartım düzeltme | ✓ | ✓ | — |
| Ödeme, avans, satış ve alıcı kaydı | ✓ | — | ✓ |
| Raporlar | ✓ | — | ✓ |
| Günlük fiyat girişi | ✓ | — | — |
| Kullanıcı yönetimi, işlem günlüğü | ✓ | — | — |

Yetki sunucuda denetlenir; menüde görünmeyen bir işlemi doğrudan çağırmak `403 YETKI_YOK` döner.
Muhasebe ekranlarında TC numarası her yerde maskelenir (KVKK, en az veri ilkesi).

## Mimari: ekran kural taşımaz, çekirdeğe sorar

Otomasyon, hexagonal yapıya eklenen **ikinci bir sürücü bağdaştırıcıdır** (birincisi HTTP API'si,
`src/fistik/kenar/api.py`). Hem yazan hem okuyan bütün işler çekirdekten geçer.

```
Tarayıcı ──► otomasyon/sunucu.py ──┬──► FistikSistemi (çekirdek) ──► SqliteDepo ──► fistik.db
                                   │      yazma işlemleri ve iş kuralları
                                   │      M-09 Raporlama (merkez/rapor.py): listeler, toplamlar, raporlar
                                   ├──► gorunum.py: kaydı ekran biçimine çevirir, arama süzgeci (SQL yok)
                                   └──► kullanicilar.py ─────────────────────────► otomasyon.db
                                          kullanıcılar, oturumlar, işlem günlüğü
```

- **Yazma yalnızca çekirdekten geçer.** Kesinti, avans düşümü, durum makinesi, fiyat dondurma,
  ödemenin bir kez yapılması gibi kurallar tek yerde kalır.
- **Raporlama yalnızca sorar** (docs/10 §3, UC-08; ders H7). Listeler ve raporlar çekirdeğin M-09
  modülünden gelir. Bu modül tabloları kendisi okumaz, depoyu yalnızca okuma portlarıyla kullanır.
  Açık avansı M-06'ya, "alınan ürün mü, ödeme bekliyor mu" sorusunu M-02'ye, günü M-11'e sorar.
  Kesintiyi yeniden hesaplamaz, ödeme kayıtlarından toplar. `tests/birim/test_rapor.py` bunu
  denetler.
- **Hangi işlemin yapılabileceğini ekran değil çekirdek söyler.** Teslimat ayrıntısı
  `islemler` alanını DM-1 geçiş tablosundan alır. Ekran yalnızca izinli formları gösterir.
- **Oran ve sınırlar ekranda yazılmaz.** Kesinti yüzdesi ve avans sınırı `/api/ben` ile çekirdekten
  gelir (`KESINTI_ORANI`, `AVANS_SINIRI`). Biri değişirse ekran ve makbuz kendiliğinden doğru kalır.
- **Kullanıcı ve oturum bilgisi ayrı veritabanındadır.** Ürünün veri modeli değişmez.
- Para ve ağırlık her katmanda metin ya da `Decimal`'dır; tarayıcıdaki toplamlar da kuruş ve
  100 gram cinsinden tam sayıyla yapılır, `float` kullanılmaz (ADR-006).

### Ders belgelerine göre yapılan düzeltme (2026-12-21)

İlk sürüm (`okuma.py`) tabloları doğrudan SQL ile okuyup açık avans, "reddedilen hariç kg" ve
"ödeme bekleyen" kurallarını kendi içinde yeniden uyguluyordu. Bu, docs/10'da **reddedilen A-4**
tasarımıdır. Ekran ayrıca durum makinesini kopyalıyordu ve kopyası yanlıştı: Sınıflandırıldı
durumunda "sınıf ver" formunu gösteriyordu, oysa DM-1'de bu geçiş yasaktır. "%2" ve "50.000 TL"
de ekrana elle yazılmıştı. Üçü de düzeltildi. Yeni rapor eskisiyle aynı örnek veride alan alan
karşılaştırıldı ve bütün sayılar birebir aynı çıktı.

## Güvenlik

- Şifreler PBKDF2-SHA256 (240.000 tur, kullanıcıya özel tuz) ile saklanır, düz metin tutulmaz.
- Oturum belirteci `HttpOnly`, `SameSite=Strict` çerezdedir; sunucuda yalnızca SHA-256 özeti
  tutulur, 12 saat sonra düşer. Şifre değişince ya da kullanıcı devre dışı kalınca oturumları kapanır.
- 5 hatalı girişten sonra hesap 5 dakika kilitlenir. Son etkin yönetici devre dışı bırakılamaz,
  rolü düşürülemez.
- TC numarası adres çubuğuna, sunucu kayıtlarına ve işlem günlüğüne yazılmaz; erişim kaydı kapalıdır.
- Sunucu yalnızca bu bilgisayardan erişilebilir (`127.0.0.1`).

## Durum

Otomasyonu bir agent yazdı ve tarayıcıda üç rolle uçtan uca denedi (2026-12-21): giriş ve
kurulum, tartım (Türkçe virgüllü giriş), sınıf, düzeltme, ödeme, avans düşümü, makbuz, rapor,
kullanıcı yönetimi ve yetki engelleri. Proje sahibinin incelemesi bekleniyor. Otomasyonun
ekranları için ayrı otomatik test yok. Raporlama ve izinli işlemler çekirdekte
`tests/birim/test_rapor.py` ile test edilir; hat (`scripts/hat.py`) yeşil.
