# Doğrulama Hattı (CI) ve Kapılar (Hafta 12)

> Hocanın üç isteği (H12-S25): **(1)** test paketi her değişiklikte kendiliğinden çalışsın, **(2)** agent bir test dosyasını değiştirdiyse insan onaylamadan birleştirilmesin, **(3)** değişiklik talebi üzerinde çalışırken eski testlerin hâlâ geçtiğini hat her seferinde denetlesin.

## 1. Hattın yapısı

Tek gerçek kaynak `scripts/hat.py`. GitHub Actions ([../.github/workflows/dogrulama.yml](../.github/workflows/dogrulama.yml)) yalnızca **ne zaman** koşacağını söyler, aşamaları bu betik koşar. Böylece yerel koşu ile CI koşusu arasında fark olmaz.

```mermaid
flowchart LR
  A[1 Derleme] --> B[2 Birim<br/>51 test]
  B --> C[3 Kara kutu kabul<br/>168 test, yalıtılmış sunucu]
  C --> D[4 Atlama kapısı<br/>atlanan ≤ 9]
  D --> E[5 Test dosyası kapısı<br/>SHA-256 + insan onayı]
  E --> F[6 Bağımlılık<br/>doğrulanmış paket listesi]
  F -. her gece .-> G[7 Mutasyon<br/>yalnızca rapor]
```

| Aşama | Ne denetler? | Neden? | Kırmızı olursa |
|---|---|---|---|
| 1 Derleme | `src/` sözdizimi | En ucuz hata önce | Hat durur |
| 2 Birim | Agent'ın beyaz kutu testleri (51) | Modül içi hızlı geri bildirim | Hat kırmızı |
| 3 Kabul | 168 kara kutu testi, her koşuda **kendi portunda, kendi veritabanıyla** yeni sunucu (`kabul_kos.py`) | Hocanın gizli testleri de kara kutu; B-G7'deki paylaşılan sunucu sorunu | Hat kırmızı |
| 4 Atlama kapısı | Atlanan test sayısı bilinen 9'u geçmiyor mu? | "Testi `skip` yapmak" test kandırma belirtisi (H11-S23). Ayrıca `FISTIK_KANCALAR_ZORUNLU=1` ile kanca bozulursa test atlanmaz, **kalır** (mutant #61, #62) | Hat kırmızı |
| 5 Test dosyası kapısı | `tests/kabul/*.py`, `pytest.ini`, `requirements-test.txt`, `kabul_kos.py` özetleri `kabul_ozetleri.sha256` ile aynı mı? | H12-S25 kapısı | İnsan `--onay "Ad: gerekçe"` vermeden yeşile dönmez |
| 6 Bağımlılık | Her paket `scripts/dogrulanmis_paketler.txt` içinde mi? `pip check` | Slopsquatting: LLM'ler var olmayan paket adları uydurur (H15) | Yeni paket insan denetimine kadar kırmızı |
| 7 Mutasyon (gece) | `scripts/mutasyon.py`, 100 mutant | Testlerin yanlış sistemi fark edip etmediği (%20'lik not) | **Kırmızı yapmaz**, yalnızca rapor eder (aşağıda §3) |

GitHub'da ek bir iş daha var: **test-dosyasi-kapisi**. PR test dosyalarına dokunuyorsa ve PR'da `test-degisikligi-onaylandi` etiketi yoksa kırmızı olur. Etiketi yalnızca inceleyen insan koyar. İkinci katman olarak [CODEOWNERS](../.github/CODEOWNERS) ve dal koruması kullanılır. Bu, katmanlı savunmadır: biri atlanırsa diğeri yakalar.

## 2. Kapıların çalıştığının kanıtı (2026-12-08)

Bir kapının "var" olması yetmez; kırmızıya dönebildiği gösterilmeli. Her deneme yedekten geri alındı.

| Deneme | Beklenen | Gözlenen |
|---|---|---|
| Tam hat, değişiklik yok | Yeşil | **YEŞİL**: derleme · birim 51/51 · kabul 168 test (159 geçti, 9 atlandı) · atlama 9/9 · 19 dosya özetle aynı · 7 doğrulanmış paket ([kayıt](../hat_kayitlari/)) |
| `test_odeme.py`'ye satır eklendi (agent'ın beklenen değeri değiştirmesi gibi), onaysız | Kırmızı | **KALDI**: "Test dosyası değişti: tests/kabul/test_odeme.py. İnsan onayı gerekli" |
| Aynı değişiklik, `--onay` ile | Yeşil, onay kayda geçer | **GEÇTİ**: "DEĞİŞTİ ama insan onayladı (…)" |
| `requirements-test.txt`'ye uydurma paket `fastapii` | Kırmızı | **KALDI**: "doğrulanmamış paket: fastapii" |
| GitHub Actions ilk koşu (Linux, 2026-12-13) | Yeşil, yerelle aynı sonuç | **YEŞİL**: 6/6 aşama, 159 geçti / 9 atlandı, 19 özet aynı ([koşu](https://github.com/YakupAltintas/fistik-projesi/actions/runs/49123749042)) |
| **GitHub PR denemesi** ([#1](https://github.com/YakupAltintas/fistik-projesi/pull/1), 2026-12-13): `test_odeme.py`'ye onaysız satır | İki kapı da kırmızı | **İKİSİ DE KALDI** ([koşu](https://github.com/YakupAltintas/fistik-projesi/actions/runs/49124559313)): `hat` aşama 5 "Test dosyası değişti", `test-dosyasi-kapisi` "insan onayı (etiket) yok" |
| Aynı PR'a yalnızca `test-degisikligi-onaylandi` etiketi | Etiket kapısı yeşil, özet kapısı kırmızı kalmalı | **Katmanlı savunma çalıştı** ([koşu](https://github.com/YakupAltintas/fistik-projesi/actions/runs/49124662890)): `test-dosyasi-kapisi` GEÇTİ, `hat` KALDI. Etiket tek başına yetmiyor |
| Etiket + inceleyenin özetleri yenilemesi | İkisi de yeşil | **İKİSİ DE GEÇTİ** ([koşu](https://github.com/YakupAltintas/fistik-projesi/actions/runs/49124679771)). PR birleştirilmeden kapatıldı, dal silindi |
| Saat kancası bozuk (mutant #61) | Kırmızı (eskiden sessizce atlanıyordu) | **ÖLDÜ** (H11 ikinci mutasyon koşusu) |

## 3. Neden mutasyon skoru bir eşik kapısı değil?

"Kapılar katmanlı savunmadır; eşik hedefe dönüşürse kandırılır" (Goodhart). Skor %80 eşiğine bağlansaydı en kolay yol, eşdeğer mutantları "öldürmek" için koda bakarak test yazmak olurdu (ör. yer tutucu numara 0 mı?). Bu, testi spesifikasyondan değil gerçekleştirmeden türetmektir. Bu yüzden gece hattı skoru **raporlar**; düşüş görülürse yaşayan yeni mutant tek tek incelenir ([16](16-gelistirme-gunlugu.md) §7.4'teki gibi).

## 4. Regresyon: değişiklik talebinde nasıl kullanılacak?

[17](17-degisiklik-talebi.md) §3'teki sırada:

1. Spesifikasyon ve **yeni testler** yazılır → hat **kırmızı** olmalı (ürün henüz değişmedi). Kırmızı görmeden ürüne geçilmez.
2. Test dosyaları değiştiği için kapı 5 de kırmızıdır → insan inceler, `--onay` ile koşar, özetleri yeniler.
3. Ürün değişir → hat yeşil olmalı. **Eski 159 testin hepsi** (beklenen değeri bilerek değiştirilenler hariç) geçmeli.
4. Her koşunun kaydı `hat_kayitlari/` altında kalır. Hoca "commit sırası ve CI kayıtları sürecin kanıtıdır" diyor.

## 5. Gözlemlenebilirlik ve SLO önerisi (isteğe bağlı kısım)

Ürün bugün kayıt (log) yazmıyor; yalnızca uvicorn'un erişim kaydı var. İlk sürüm için önerilen SLO:

> **SLO:** Ödeme isteklerinin (`POST /teslimatlar/{no}/odeme`) %99'u 1 saniyeden kısa sürede ve 5xx olmadan cevaplanır (28 günlük pencere).

**Hata bütçesi:** Hasat yoğunluğunda günde ~500 ödeme varsayımıyla (KS-01, müşteri sorusu açık) 28 günde ~14.000 istek → bütçe %1 = **140 kötü istek**. Bütçenin yarısı ilk haftada biterse yeni özellik dağıtımı durur, önce güvenilirlik düzeltilir.

**KVKK bulgusu (Hafta 15'e bağlanır):** Taslak sözleşmede üretici sorgusu `GET /ureticiler?tc=…`. TC kimlik no URL'de olduğu için **uvicorn erişim kaydına ve varsa vekil sunucu kayıtlarına düz metin olarak yazılır**. Öneriler:

1. Çalıştırırken `--no-access-log` kullanmak (kısa vadeli, ürüne dokunmaz).
2. Sorguyu `POST /ureticiler/ara {tcKimlikNo}` biçimine çevirmek. Bu bir sözleşme kararıdır; hocanın sözleşmesi gelince bakılacak (ADR-008).
3. Yapılandırılmış kayıt eklenirse TC ilk 3 ve son 2 hane dışında maskelenir: `123******01`.

## 6. Satır sonu düzeltmesi (2026-12-13, git deposu açılırken)

Depo açılırken 19 metin dosyasında Windows satır sonu (CRLF) bulundu; bunların 6'sı özetli test dosyasıydı (`conftest.py`, `kurulum.py`, `test_fiyat.py`, `test_sozlesme_hatalari.py`, `test_teslimat.py`, `requirements-test.txt`). Nedeni: Windows'ta Python'un metin kipinde yazması. Linux'taki CI bu dosyaları LF ile alacağı için test dosyası kapısı **haksız yere** kırmızı olacaktı.

Yapılan: bütün metin dosyaları LF'ye çevrildi (bayt bayt denetlendi: tek fark `\r`), `.gitattributes` ile `eol=lf` sabitlendi, 6 özet yenilendi. **Hiçbir testin içeriği değişmedi.** Bu, kapının bir insan kararıyla güncellendiği bir durumdur ve burada kayda geçirilmiştir.

**PR denemesinin bulduğu açık (düzeltildi):** `pull_request` olayı varsayılan olarak etiket eklenmesini dinlemiyor. İnceleyen etiketi koysa bile `test-dosyasi-kapisi` yeniden koşmayacak ve kırmızı kalacaktı. İş akışına `types: [opened, synchronize, reopened, labeled, unlabeled]` eklendi (commit 9bc8a12); yukarıdaki ikinci satır bu düzeltmenin çalıştığını gösteriyor.
