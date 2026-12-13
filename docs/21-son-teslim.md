# Son Teslim Kontrol Listesi (Hafta 15)

> Hocanın listesi (H15-S24): **ürün · güncel spesifikasyon · test paketi · hata kaynağı analizi raporu · karar kayıtları**. Final haftasında gizli testler ve hatalı sürümler uygulanır, sonra ~10 dk sözlü savunma yapılır.
> Durum: 2026-12-08. Görselleştirilmiş özet: [../teslim/BMH405_Fistik_Son_Teslim_Raporu.pdf](../teslim/BMH405_Fistik_Son_Teslim_Raporu.pdf).

## 1. Teslim paketinin beş parçası

| Parça | Nerede? | Durum | Eksik olan |
|---|---|---|---|
| **Ürün** | `src/fistik/` (merkez 12 modül, kenar 3 bağdaştırıcı), `requirements.txt` | ✅ Çalışıyor: hat yeşil | Hocanın arayüz sözleşmesi gelince yalnızca `kenar/api.py` (ADR-008) |
| **Güncel spesifikasyon** | docs/00–13 (varsayımlar, belirsizlikler, senaryolar, 28 AC, durum makineleri, sözleşmeler, modüller, mimari, C4 ve arayüz) | ✅ Hafta 11'de güncellendi (boş alan kuralı, avans 404) | Müşteri cevapları (9 "?" hücresi, açık B-xx'ler) |
| **Test paketi** | `tests/kabul/` (168 kara kutu testi), `tests/birim/` (51), `scripts/` (hat, kapsam, mutasyon) | ✅ 159 geçti, 9 kasıtlı atlandı; mutasyon %84,7 (eşdeğerler hariç %98,8) | — |
| **Hata kaynağı analizi raporu** | [19](19-hata-kaynagi-raporu.md) | ⚠️ Şablon + 19 hatalık prova hazır | **Gizli testler açılınca** gerçek satırlar (H13) |
| **Karar kayıtları** | [adr/](adr/README.md) ADR-001…008 | ✅ 8 ADR | Değişiklik talebi gelince ADR-009 |

Destek belgeleri: geliştirme günlüğü [16](16-gelistirme-gunlugu.md), değişiklik talebi hazırlığı [17](17-degisiklik-talebi.md), CI hattı [18](18-ci-hatti.md), savunma hazırlığı [20](20-savunma-hazirligi.md).

## 2. Güvenlik, KVKK ve sorumluluk (Hafta 15)

| Konu | Hocanın sorusu | Bizdeki durum |
|---|---|---|
| Bağımlılıklar (slopsquatting) | "Agent'ınız hangi paketleri kurdu? Hepsinin gerçek olduğunu kontrol ettiniz mi?" | Ürün: fastapi, uvicorn, pydantic. Test: pytest, hypothesis, httpx, coverage. 7 paket `scripts/dogrulanmis_paketler.txt`'de sürümüyle; listede olmayan paket hattı kırmızı yapıyor (`fastapii` ile denendi, [18](18-ci-hatti.md) §2) |
| En az yetki | Agent'a gerçek veri, şifre, `.env` verildi mi? | Hayır. Agent'a yalnızca spesifikasyon, sözleşme ve testler verildi ([15](15-gelistirme-baglam-paketi.md)). Test verisi sentetik: TC'ler `10000000001`'den sayılarak üretiliyor; gerçek kişi verisi yok |
| KVKK: kişisel veri | Üretici adı, TC, telefon nerede saklanıyor, nereye gidiyor? | SQLite dosyası `.gitignore`'da (ADR-003). Cevaplarda TC hiç dönmüyor (Hyrum tablosu). **Bulgu:** `GET /ureticiler?tc=…` TC'yi URL'ye koyuyor, erişim kaydına düşüyor → öneriler [18](18-ci-hatti.md) §5 |
| KVKK: LLM sağlayıcısı | Kişisel veri bir LLM'e gönderiliyor mu? | Sistemde LLM özelliği yok. Geliştirmede agent'a gerçek üretici verisi gönderilmedi |
| Para kararları | Para kararlarını kim veriyor? | Yalnızca belirlenimci modüller (`hakedis`, `avans`, `odeme`); hepsi `Decimal`. Agent'ın para koduna insan onay noktası uygulandı ([16](16-gelistirme-gunlugu.md) §3) |
| Mesleki sorumluluk (ACM/IEEE) | Doğrulanmamış kod "bitti" sayıldı mı? | Hayır. Her tur bağımsız kabul koşusu, mutasyon ve hat kaydıyla kapandı. Bilinen sınırlar belgelerde açıkça yazılı (ör. B-G7 kesin kanıtlanmadı; bazı testler bağımsız kâhin değil, regresyon) |

## 3. Teslimden önce benim yapmam gerekenler

1. ~~ADR-002 kişisel gerekçe~~ **Yazıldı (2026-12-13).** Savunmadan önce oku; kendi cümlelerinle anlatabilmelisin. Hocaya e-posta taslağı: `teslim/hocaya-eposta.md`; konuşma metni: `teslim/savunma-konusma-metni.md`.
2. **Hocaya yazılı sorular:** arayüz sözleşmesi; tek kişilik çalışma onayı; test kancalarının (`/_test/sifirla`, `/_test/saat`) gizli testlerde nasıl karşılanacağı; düzeltmeyi yapan kişinin kimliği (B-G6).
3. **Müşteri cevapları** gelince: 9 atlanan testi aç, ADR-005'i kabul et ya da değiştir.
4. ~~GitHub deposu~~ **Yapıldı (2026-12-13):** [YakupAltintas/fistik-projesi](https://github.com/YakupAltintas/fistik-projesi), herkese açık; CODEOWNERS dolduruldu, `test-degisikligi-onaylandi` etiketi oluşturuldu, ilk CI koşusu yeşil. Kalan: dal koruması (tek kişilik çalışmada kendi PR'ını onaylayamadığın için "review" değil, yalnızca "status check" zorunlu tutulmalı).
5. **Değişiklik talebi** (H11'de dağıtılan belge): [17](17-degisiklik-talebi.md) §3 kontrol listesi.
6. **Gizli testler açılınca** (H13): [19](19-hata-kaynagi-raporu.md) §1.1'i doldur; açılan teste özel kod yazma.
7. Bütün belgeleri baştan sona bir kez oku; savunmada her şeyi ben açıklayacağım ([20](20-savunma-hazirligi.md)).
