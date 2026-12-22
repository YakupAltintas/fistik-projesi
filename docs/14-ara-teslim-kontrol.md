# Ara Teslim Kontrol Listesi (Hafta 9)

Hocanın listesi (H9-S26), maddeler birebir. Her madde için "kendinize sorun" sorusu, cevabımız ve kanıtın bulunduğu yer.

**Durum işaretleri:** ✅ hazır · ⚠️ hazır ama bir eksiği var · ❌ yapılmadı

| Parça | Hafta | Hocanın sorusu | Cevabımız | Durum | Nerede |
|---|---|---|---|---|---|
| Kapsam diyagramı ve belirsizlik kaydı | 4–5 | Her dış varlık ve ok etiketli mi? Açık belirsizlikler "AÇIK" diye işaretli mi? | Diyagramdaki 10 okun hepsi etiketli; kantar cihazı ve banka kesikli çizildi. 40 belirsizliğin hepsi "AÇIK", her biri için LLM'in sessiz varsayımı yazılı. | ✅ | [04](04-kapsam-diyagrami.md), [01](01-belirsizlik-kaydi.md) |
| Kabul kriterleri | 5 | Given-When-Then; somut değerler; sınır örnekleri; dışarıdan gözlenebilir mi? | 28 kriter "Verilen / Olduğunda / O zaman" biçiminde; hepsi TL ve kg cinsinden somut; 6'sında sınır tablosu; hiçbiri iç yapıya (tablo, sınıf) bakmıyor. | ✅ | [06](06-kabul-kriterleri.md) |
| Durum makineleri ve sözleşmeler | 6 | Geçiş tablosundaki "?" hücreleri soruldu mu? Değişmezler yazıldı mı? | 7 "?" hücresinin hepsi müşteri saati 3'ün soru listesinde, ama **cevapları yok** (cevap günlüğü boş). 11 değişmez ve 7 işlem sözleşmesi yazıldı. | ⚠️ | [08](08-durum-makineleri.md), [09](09-sozlesmeler-degismezler.md), [02](02-musteri-sorulari.md) |
| Modül listesi ve C4 çizimleri | 7–9 | Her modülün gizlediği karar tek cümleyle yazılı mı? | 12 merkez modülü ve 5 bağdaştırıcının her birinin gizlediği karar tek cümle. C4 bağlam, kapsayıcı ve bileşen düzeyi çizildi. | ✅ | [10](10-moduller.md), [12](12-c4-ve-arayuz.md) §1–3 |
| Karar kayıtları | 9 | En az üç kayıt; seçenekler, gerekçe ve olumsuz sonuçlar var mı? | 7 kayıt; her birinde 3–4 seçenek, reddedilen her seçeneğin gerekçesi, olumlu **ve** olumsuz sonuçlar. ADR-005 müşteri kararı beklediği için "Önerildi". **ADR-002'deki kişisel gerekçe senin yazman gereken bir yer tutucu.** | ⚠️ | [adr/](adr/README.md) |
| Kara kutu doğrulama paketi | 5–6 | Testler arayüz sözleşmesi üzerinden, kabul kriterleri ve durum makinelerinden türetildi mi? | 28/28 kabul kriteri, DM-1'in 28 hücresi, 11 değişmez ve 4 Hyrum davranışı teste bağlı (113 test, sistem yokken atlanıyor). Testler **bizim taslak sözleşmemiz** üzerinden çalışıyor; hocanın sözleşmesi gelince yalnızca sürücü değişecek. | ⚠️ | [13](13-dogrulama-paketi.md), [../tests/kabul/](../tests/kabul/) |

---

## Teslimden önce senin yapman gerekenler

Bunları AI yapamaz; hoca özellikle "bize ait" diyor (H4-S22, H5-S26, H9-S14).

1. **Hocaya sor (öncelik sırasıyla):**
   - Ara teslimin **biçimi ve son tarihi** (H9 açılışı: "bu derste netleştirin").
   - **Problem tanımı belgesi ve arayüz sözleşmesi** — elimizde yok; gizli testler (%30) sözleşme üzerinden çalışıyor.
   - **Tek kişi** çalışmanın onaylı olup olmadığı ve Hafta 10'daki **rol değişiminin** tek kişide nasıl yapılacağı.
   - Sözleşmede **saat ve sıfırlama** kancası olup olmadığı ([12](12-c4-ve-arayuz.md) §4).
2. **Müşteri cevaplarını topla:** Müşteri saatlerinde diğer grupların aldığı cevaplar ortak belgede paylaşılıyor (H4-S28). O belgeye ulaşıp [02](02-musteri-sorulari.md)'deki cevap günlüğüne ve belirsizlik kaydına işle. En önemli üçü: fiyat anı (B-02), ödeme sırası (B-20/21), aynı gün iki teslimat (B-01).
3. **ADR-002'ye kişisel gerekçeni yaz** (ör. "Python'u daha önce … dersinde kullandım"). Hoca uydurulmuş gerekçeye karşı uyarıyor.
4. **Bütün belgeleri bir kez kendin oku** ve katılmadığın yeri değiştir. Sözlü savunmada (%20) her kararı tek başına açıklaman gerekecek; en çok sorulacak yerler: ADR-004 (çift ödeme), ADR-006 (yuvarlama, AC-22b), karar tablosu (13 §3).
5. **Kabul kriterlerindeki değerleri onayla:** %2 kesinti, 50.000 TL avans sınırı, 400/350/300 TL fiyatlar birer varsayım (V-xx). Müşteri farklı söylerse yalnızca ilgili satırlar ve testteki beklenen değerler değişir.

## Ara teslimden sonra (Hafta 10)

- Geliştirme başlıyor ve roller yer değiştiriyor (H9-S26 alt satırı).
- Ürün kodunu üreten agent oturumu **bu test paketini değiştiremez**; testler kırılınca önce spesifikasyona bakılır (README, kural 3).
- İlk dilim: tart → sınıf ver → öde ([11](11-mimari-ve-kalite.md) §7). Bu dilim `test_odeme.py`'deki karar tablosunu geçene kadar başka özelliğe geçilmez.
