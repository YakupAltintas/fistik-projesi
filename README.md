# Siirt Fıstığı Alım ve Üretici Ödeme Sistemi — BMH405 Dönem Projesi

Bu klasör, projeyi hocanın haftalık sırasına göre adım adım yürütmek içindir.
Genel kurallar ve puanlama: [../PROJE_DIKKAT_EDILECEKLER.md](../PROJE_DIKKAT_EDILECEKLER.md)

> ⚠️ **Eksik belgeler:** Hocanın Hafta 3'te dağıttığı **problem tanımı belgesi** ve **arayüz sözleşmesi** elimizde yok.
> Şimdilik hocanın slaytındaki proje tanımına (H3-S24) dayanıyoruz. Belgeler bulununca bütün dokümanlar onlara göre güncellenecek.
> Gizli kabul testleri (%30) o sözleşme üzerinden çalışıyor. Hafta 10'da sözleşmeyi beklemeden **bizim taslak sözleşmemizle** geliştirmeye başlandı ([ADR-008](docs/adr/ADR-008-taslak-sozlesmeyle-gelistirme.md)). Sözleşme biçimi yalnızca iki dosyada saklı: `src/fistik/kenar/api.py` ve `tests/kabul/surucu.py`. Gerçek sözleşme gelince yalnızca bu ikisi değişecek.

## Hocanın verdiği proje tanımı (H3-S24, birebir)

> Bir alım firması ya da kooperatif, üreticilerden fıstık teslim alıyor ve ödeme yapıyor. Sistemin konuları:
> Üretici kaydı · Kantar tartımı · Kalite sınıflandırması · Günlük fiyat · Avans ve kesintiler · Ödeme · Depo stoku · Raporlama
>
> Örnek belirsizlik: Aynı üretici aynı gün iki kez teslimat yaparsa ne olur? Tartımdan sonra fiyat değişirse hangi fiyat geçerli?

## Yol haritası (hocanın sırası)

| Adım | Hafta | Çıktı | Dosya | Durum |
|---|---|---|---|---|
| 1 | H3–H4 | Belirsizlik kaydı (≥10 belirsizlik + LLM varsayımı) | [docs/01-belirsizlik-kaydi.md](docs/01-belirsizlik-kaydi.md) | Taslak |
| 1 | H4 | Önceliklendirilmiş müşteri soruları | [docs/02-musteri-sorulari.md](docs/02-musteri-sorulari.md) | Taslak |
| 1 | H4 | Paydaş soğanı | [docs/03-paydaslar.md](docs/03-paydaslar.md) | Taslak |
| 2 | H5 | Çalışma varsayımları (V-01…V-19) | [docs/00-calisma-varsayimlari.md](docs/00-calisma-varsayimlari.md) | Taslak |
| 2 | H5 | Kapsam diyagramı | [docs/04-kapsam-diyagrami.md](docs/04-kapsam-diyagrami.md) | Taslak |
| 2 | H5 | Kullanım senaryoları (UC-01…UC-08) | [docs/05-kullanim-senaryolari.md](docs/05-kullanim-senaryolari.md) | Taslak |
| 2 | H5 | Kabul kriterleri (AC-01…AC-27, AC-22b) | [docs/06-kabul-kriterleri.md](docs/06-kabul-kriterleri.md) | Taslak |
| 2 | H5 | Kalite senaryoları (KS-01…KS-08) | [docs/07-kalite-senaryolari.md](docs/07-kalite-senaryolari.md) | Taslak |
| 3 | H6 | Durum makineleri (teslimat, avans), geçiş tabloları, türetilen testler, veri tipleri | [docs/08-durum-makineleri.md](docs/08-durum-makineleri.md) | Taslak |
| 3 | H6 | Değişmezler (INV-01…INV-11), işlem sözleşmeleri (S-01…S-07) | [docs/09-sozlesmeler-degismezler.md](docs/09-sozlesmeler-degismezler.md) | Taslak |
| 4 | H7 | Modül listesi (her biri gizlediği kararla), derin arayüzler, bağımlılıklar, iki ayrıştırmanın karşılaştırması | [docs/10-moduller.md](docs/10-moduller.md) | Taslak |
| 5 | H8 | Mimari stil (hexagonal monolit), portlar, stil karşılaştırması, kalite nitelikleri, senaryo → karar zincirleri, ödünleşimler | [docs/11-mimari-ve-kalite.md](docs/11-mimari-ve-kalite.md) | Taslak |
| 6 | H9 | Karar kayıtları (ADR-001…007) | [docs/adr/](docs/adr/README.md) | Taslak |
| 6 | H9 | C4 çizimleri (bağlam, kapsayıcı, bileşen), arayüz sözleşmesi taslağı, Hyrum notları, tasarım kalıpları | [docs/12-c4-ve-arayuz.md](docs/12-c4-ve-arayuz.md) | Taslak |
| 6 | H9 | Kara kutu doğrulama paketi: denklik/sınır, karar tablosu, test kataloğu, mutant tablosu | [docs/13-dogrulama-paketi.md](docs/13-dogrulama-paketi.md) · [tests/kabul/](tests/kabul/) | Taslak (ara teslimde 113 test; Hafta 10'da 140) |
| 6 | H9 | **ARA TESLİM** kontrol listesi ve teslimden önce yapılacaklar | [docs/14-ara-teslim-kontrol.md](docs/14-ara-teslim-kontrol.md) | 3 ✅ · 3 ⚠️ |
| 7 | H10 | Bağlam paketi, görev ayrıştırması, onay noktaları; ADR-008 | [docs/15-gelistirme-baglam-paketi.md](docs/15-gelistirme-baglam-paketi.md) | Tamam |
| 7 | H10 | Ürün kodu (ayrı agent oturumu): merkez 12 modül, kenar 3 bağdaştırıcı, 51 birim testi | [src/fistik/](src/fistik/) · [tests/birim/](tests/birim/) | Tur 1 bitti |
| 7 | H10 | Bağımsız doğrulama: kabul 104 geçti / 9 kasıtlı atlandı, test dosyaları değişmedi, elle 4/4 mutant öldü, bulguların kaynağı | [docs/16-gelistirme-gunlugu.md](docs/16-gelistirme-gunlugu.md) | Tur 1 bitti |
| 8 | H11 | Kapsam ve mutasyon ölçümü, yaşayan mutantların sınıflandırılması, boş alan kuralı, 29 yeni test | [docs/16-gelistirme-gunlugu.md](docs/16-gelistirme-gunlugu.md) §7 · [scripts/](scripts/) | Tamam |
| 8 | H11 | Değişiklik talebi: etki analizi şablonu, hocanın örnek talebiyle prova, regresyon taban çizgisi | [docs/17-degisiklik-talebi.md](docs/17-degisiklik-talebi.md) | Gerçek talep bekleniyor |
| 9 | H12 | Doğrulama hattı (6 aşama + gece mutasyonu), test dosyası kapısı, atlama kapısı, bağımlılık kapısı; kapıların kırmızıya döndüğünün kanıtı | [docs/18-ci-hatti.md](docs/18-ci-hatti.md) · [scripts/hat.py](scripts/hat.py) · [.github/workflows/dogrulama.yml](.github/workflows/dogrulama.yml) | Tamam: [GitHub'da çalışıyor](https://github.com/YakupAltintas/fistik-projesi/actions) |
| 10 | H13–H14 | Hata kaynağı analizi: şablon + 19 hatalık prova; sözlü savunma hazırlığı ve canlı değişiklik provaları | [docs/19-hata-kaynagi-raporu.md](docs/19-hata-kaynagi-raporu.md) · [docs/20-savunma-hazirligi.md](docs/20-savunma-hazirligi.md) | Gizli testler bekleniyor |
| 11 | H15 | **SON TESLİM** kontrol listesi, güvenlik/KVKK; görselleştirilmiş rapor (PDF) | [docs/21-son-teslim.md](docs/21-son-teslim.md) · [teslim/](teslim/) | Hazır; eksikler listede |

## Sistemi kullanma: Fıstık Alım Otomasyonu

Alım merkezini ekrandan yönetmek için kullanıcı girişli web paneli: tartım, sınıf, düzeltme,
ödeme, avans, günlük fiyat, aranabilir kayıt listeleri, grafikli raporlar, yazdırılabilir
tartım fişi ve ödeme makbuzu, kullanıcı rolleri (yönetici, kantar görevlisi, muhasebe).

```powershell
.venv\Scripts\python.exe otomasyon\baslat.py --ornek
```

`--ornek` 30 günlük örnek veriyle açar (kullanıcılar: `yonetici` / `yonetici123`, `kantar` /
`kantar123`, `muhasebe` / `muhasebe123`). Gerçek kullanım için `--ornek` olmadan başlatın; ilk
açılışta yönetici hesabı oluşturulur. Kısayollar: `Otomasyon-Tanitim.bat`, `Otomasyon.bat`.
Tarayıcı kendiliğinden açılır: http://localhost:8000/.

Otomasyon [`otomasyon/`](otomasyon/) klasöründedir ve çekirdeğe eklenen ikinci bir sürücü
bağdaştırıcısıdır: yazma işlemlerini `FistikSistemi` üzerinden yapar (iş kuralları tek yerde
kalır), listeleri ve raporları veritabanını salt okunur açarak çıkarır, kullanıcı ve oturumları
ayrı bir veritabanında tutar. `src/` altındaki ürün koduna, testlere ve arayüz sözleşmesine
dokunmaz; ödevin değerlendirme ölçütlerinden biri değildir. Ayrıntılar, roller ve güvenlik:
[otomasyon/README.md](otomasyon/README.md). Otomasyonu bir agent yazdı ve tarayıcıda üç rolle
uçtan uca denedi (2026-12-21); proje sahibinin incelemesi bekleniyor.

## Testleri çalıştırma

Çalışan bir sistem yokken bütün testler atlanır (hoca buna izin veriyor, H9-S26 NOT).

```powershell
pip install -r requirements-test.txt
```

Sistemi test modunda başlat (ayrı bir terminalde):

```powershell
pip install -r requirements.txt
```

```powershell
$env:FISTIK_TEST_MODU="1"; python -m uvicorn fistik.uygulama:app --app-dir src --port 8000
```

**Bütün hat** (derleme → birim → kabul → kapılar → bağımlılık; CI ile aynı):

```powershell
python scripts/hat.py
```

**Yalnızca kabul paketi** — sunucuyu kendisi açıp kapatan yalıtılmış koşu (tek komut):

```powershell
python scripts/kabul_kos.py -q
```

Ya da elle: kabul paketini koş (başka bir terminalde):

```powershell
$env:FISTIK_SUT_URL="http://127.0.0.1:8000"; pytest
```

Kapsam ve mutasyon (Hafta 11; `pip install coverage` gerekir):

```powershell
python scripts/kapsam.py
```

```powershell
python scripts/mutasyon.py -j 4 --rapor mutasyon_raporu.md
```

Tek dosya için: `python scripts/mutasyon.py --dosya avans.py`. Bu betiklerde ve `kabul_kos.py`'de `FISTIK_KANCALAR_ZORUNLU=1` açıktır: sıfırlama ya da saat kancası çalışmazsa testler atlanmaz, **hata** verir.

Birim testleri (sunucu gerekmez):

```powershell
python -m pytest tests/birim
```

> Aynı sunucuya aynı anda iki test koşusu bağlama: test kancası (`/_test/sifirla`) diğerinin verisini siler ([docs/16](docs/16-gelistirme-gunlugu.md) B-G7).

## Roller

Proje **tek kişiyle** yürütülüyor. Hocanın düzeni 11 ikili + 1 üçlü grup (H3-S27); tek kişi çalışmanın onaylandığını ve rol değişiminin (H10) nasıl uygulanacağını hocaya sormak gerekir.

| Rol | Sorumluluk | Kim |
|---|---|---|
| Belirtici | Spesifikasyonun sahibi | Ben |
| Doğrulayıcı | Test paketinin sahibi | Ben |

**Bağımsız doğrulamayı tek kişiyle korumak için kurallar** (hocanın gerekçesi: testleri kodu yazan kaynak yazarsa testler kodu değil varsayımı doğrular, H1-S30, H3-S23):
1. Test paketi ve beklenen sonuçlar **koddan önce**, yalnızca spesifikasyona (kabul kriterleri, durum makineleri, karar tabloları) bakılarak yazılır.
2. Ürün kodunu üreten agent oturumu ile test yazan oturum **ayrı** tutulur; kodu yazan oturuma test dosyalarını değiştirme yetkisi verilmez.
3. Bir test kırılınca beklenen değer koda göre değiştirilmez; önce spesifikasyona dönülür.
4. Sözlü savunmada spesifikasyonun, testlerin, ADR'lerin ve hata raporunun tamamını tek başıma açıklayabilmeliyim.

## Bu dokümanlarda AI kullanımı

Hoca AI kullanımına izin veriyor, ama şu işler **bize ait** (H4-S22, H5-S26, H9-S14):
- Belirsizliklerin **cevaplarını** müşteri verir; AI'ın önerisi yalnızca varsayımdır.
- Kabul kriterlerindeki değerleri ve testlerdeki beklenen sonuçları biz onaylarız.
- ADR gerekçelerini biz yazarız.

Bu yüzden taslaklarda müşteri cevabı gerektiren her şey **AÇIK** olarak işaretlidir.
