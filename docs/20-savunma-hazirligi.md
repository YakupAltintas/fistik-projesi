# Sözlü Savunma Hazırlığı (Hafta 14–15)

> Biçim (H14-S24): ~10 dakika. **3 dk sunum** (en önemli iki karar + en çok şey öğreten hata) · **4 dk bireysel sorular** (spesifikasyon, testler, karar kayıtları, hata kaynağı analizi) · **3 dk canlı değişiklik** (küçük yeni gereksinim → hangi spesifikasyon, test, modül, karar etkilenir?).
> Ölçülen: Naur'un üç yeteneği — sistemi dünyayla eşleştirmek, gerekçeleri açıklamak, değişikliğe yapıya uygun cevap vermek. Projeyi tek başıma yaptığım için "o kısmı arkadaşım yaptı" durumu yok; **her şeyi ben açıklayacağım**, agent'ın yazdığı kod dahil.

## 1. Üç dakikalık sunum taslağı

**Açılış (20 sn).** Siirt fıstığı alım ve üretici ödeme sistemi: tartım, günlük fiyat, kalite sınıfı, avans ve ödeme. Para hesaplayan bir sistem; en pahalı hata yanlış ya da iki kez ödeme.

**Karar 1 — Ödeme bölünmez (ADR-004), 60 sn.**
- *Sorun:* Ödeme dört şeyi birlikte değiştiriyor: ödeme kaydı, avans düşümü, teslimat durumu, açık avans. Yarısı yazılırsa para kaybolur (INV-05).
- *Karar:* Tek iş birimi, `BEGIN IMMEDIATE` yazma kilidi, hata olursa `ROLLBACK`; ikinci savunma olarak `odeme.teslimat_id UNIQUE`; `istekKimligi` ile aynı isteğin tekrarı ilk cevabı döner.
- *Kanıt:* Yazma kilidini kaldıran mutant (M5) eşzamanlılık testinde **5 tekrardan birinde** öldü; tekrarın neden gerekli olduğunu gösterdi. UNIQUE'yi kaldıran mutant (M6) yaşadı ve bunun **eşdeğer** olduğunu gösterdim: kilit varken kısıt görünmez, ikinci savunma hattıdır.

**Karar 2 — Para `Decimal`, kuruşa yarım yukarı, metin olarak taşınır (ADR-006), 50 sn.**
- *Sorun:* 0,1 + 0,2 ≠ 0,3. Kesinti %2, yuvarlama kuralı müşteri sorusu (B-37).
- *Karar:* Hiçbir yerde `float` yok; JSON'dan bile `Decimal` okunuyor; değer ve kesinti ayrı ayrı kuruşa `ROUND_HALF_UP`; sözleşmede tutarlar 2 basamaklı metin.
- *Kanıt:* AC-22 `float` mutantını öldürmüyordu; bunu görünce AC-22b'yi (10,1 kg × 300,45 = 3.034,545 → 3.034,55) ekledim ve öldü.

**En çok şey öğreten hata (50 sn) — "hep tek avans" (P-10).**
- Ödeme karar tablom sınırları dikkatle sınıyordu (hak ediş 4.900; avans 0 / 1.000 / 4.899,99 / 4.900 / 4.900,01 / 10.000) ve kapsam o satırda %100'dü.
- Ama her satırda **tek** avans vardı. Mutasyon aracı, mahsup döngüsünde kalan hak edişi **azaltmak yerine artıran** bir hatayı yakalayamadığımızı gösterdi: iki avansla üreticiye eksi para ödenecekti.
- *Ders:* Kapsam "hangi satır çalıştı" der, "sonuç denetlendi mi" demez. Sayılabilir her şey için 0 / 1 / çok denklik sınıfı. Şimdi 3.000 + 3.000 avans, 4.900 hak ediş testiyle öldü.

## 2. Bireysel sorulara hazırlık (en olası sorular)

| Konu | Soru | Kısa cevabım | Nerede? |
|---|---|---|---|
| Spesifikasyon | En önemli belirsizliğin neydi? | Fiyatın hangi anda geçerli olduğu (B-02): tartım anı mı, sınıflandırma mı, ödeme mi? Tartım anını varsaydım (V-01), ADR-005 bu yüzden "Önerildi"; AC-09'un tam değişim saniyesi testi bu yüzden atlanıyor | 01, 00, ADR-005 |
| Spesifikasyon | Bir değişmez söyle, nasıl test ettin? | INV-03: ödenecek tutar asla eksi olmaz. Hypothesis rastgele işlem dizileri üretiyor, her adımdan sonra denetliyor | 09, `test_degismezler.py` |
| Durum makinesi | Ödendi bir teslimata ne olur? | Son durum; düzeltme, yeniden sınıflandırma, ikinci ödeme reddedilir. 28 hücrenin her biri için test var; 7 "?" hücresi müşteri kararı bekliyor | 08, `test_durum_makinesi.py` |
| Testler | Testlerin yanlış bir sistemi fark edebiliyor mu? | 100 mutant: %84,7 öldü. Yaşayan 15'in 13'ü eşdeğer, 1'i ölü kod, 1'i sözleşmeden görünmeyen iç durum. Eşdeğerleri öldürmek için koda bakarak test yazmadım (Goodhart) | 16 §7 |
| Testler | Test bağımsızlığını nasıl korudun? | Testleri koddan önce spesifikasyondan yazdım; kodu ayrı bir agent oturumu yazdı; test dosyalarının SHA-256 özetleri hatta denetleniyor. Dürüst not: hata önceliği ve boş alan kuralı testleri kodu gördükten sonra yazıldığı için **regresyon** testidir, bağımsız kâhin değil | 15, 16 §5, §7.7 |
| ADR | Neden mikro servis değil? | Tek kooperatif, tek kantar; dağıtık işlem ödemenin bölünmezliğini zorlaştırırdı (ADR-001, ADR-004) | ADR-001 |
| ADR | Neden Python + FastAPI? | *(Kişisel gerekçemi ADR-002'ye kendim yazacağım.)* Teknik taraf: `Decimal` standart kütüphanede; otomatik sözleşme belgesi (Swagger) | ADR-002 |
| Hata analizi | Hataların çoğu nereden geldi? | %42 test paketimizin eksikliği, %37 spesifikasyon, %16 agent davranışı, %5 sorulmamış soru, %0 ürün | 19 §2.1 |
| CI | Agent test dosyasını değiştirirse ne olur? | Hat kırmızı olur: SHA-256 kapısı + GitHub'da etiket kapısı + CODEOWNERS. Denedim: `test_odeme.py`'ye bir satır ekleyince hat kaldı | 18 §2 |
| Güvenlik | Agent hangi paketleri kurdu, gerçekler mi? | Yalnızca fastapi, uvicorn, pydantic (ürün); testler için pytest, hypothesis, httpx, coverage. 7'si de doğrulanmış listede; listede olmayan paket hattı kırmızı yapıyor (uydurma `fastapii` ile denedim) | 18, `scripts/dogrulanmis_paketler.txt` |

## 3. Canlı değişiklik provaları

### 3.1 "Aynı üretici aynı gün en fazla iki teslimat yapabilir"

| Katman | Etki |
|---|---|
| Belirsizlikler | Reddedilen (RET) teslimat sayılır mı? Tartım düzeltmesi yeni teslimat mı? "Gün" = V-04 (Türkiye saatiyle 00:00:00–23:59:59) — bunu zaten tanımlamıştık. Üçüncü teslimat reddedilince ürün kantarda ne olacak (geri mi götürülecek)? |
| Kabul kriterleri | AC-07 ("aynı gün iki teslimat kabul") korunur; yeni AC: 3. teslimat red. **Sınırlar:** 2. kabul, 3. red; 23:59:59'da 2. + ertesi gün 00:00:00'da 1. kabul (gün sınırı); başka üreticinin teslimatları sayılmaz |
| Durum makinesi | DM-1 değişmez (yeni durum yok); TARTILDI'ya giriş için yeni ön koşul |
| Sözleşme | S-02 ön koşulu: `o günkü teslimat sayısı < 2`; yeni hata kodu `409 GUNLUK_TESLIMAT_SINIRI` (durum/çakışma sınıfı, 404 → 422 → 409 önceliğine uyar) |
| Modüller | **1 modül:** M-02 teslimat (`merkez/teslimat.py` `tart`) + depo portuna "üreticinin o günkü teslimat sayısı" sorgusu. Gün hesabı zaten `takvim` modülünde (bilgi gizleme işe yarıyor) |
| Testler | Yeni testler `test_teslimat.py`'de. **Kurulumu etkilenebilecek testler:** aynı üreticiye döngüyle teslimat yapanlar — `test_degismezler.py` (Hypothesis modeli yeni kuralı bilmeli), `test_hyrum.py` hy01/hy02, `test_odeme.py` `test_ac25`. Beklenen değerleri değişmez, yalnızca kurulumda üretici çeşitlendirilir |
| ADR | Yeni ADR gerekmez (kural tek modülde); RET'in sayılıp sayılmadığı müşteri kararıysa kısa bir ADR |
| Sıra | Spesifikasyon → yeni testler **kırmızı** → hat kırmızı (test kapısı insan onayı) → ürün → hat yeşil, eski 159 test geçiyor |

### 3.2 "Avans, teslimat değerinin %40'ını geçemez"

Ayrıntılı prova [17](17-degisiklik-talebi.md) §2'de (hocanın H11 örnek talebi ile neredeyse aynı). Özet: **2 modül** (M-06 avans + M-02'ye sorgu); V-11 ve INV-04 değişir; sınır testleri tam %40 kabul / %40 + 1 kuruş red; en büyük etki testlerin **kurulumunda** (avansı teslimatsız veren testler), beklenen değerlerde değil. Kritik soru: ödeme yapıldıkça teminat azalır, açık avans teminatı aşarsa ne olur?

### 3.3 Hazır cevap kalıbı (her yeni gereksinim için)

1. **Önce belirsizlik:** cümlede hangi kelime iki anlama gelebilir? (H4'ün altı türü)
2. **Spesifikasyon:** hangi V-xx, AC, S-xx, INV, DM hücresi?
3. **Modül:** hangi karar hangi modülde gizli? Kaç modül değişir? (Hafta 7 tahminiyle karşılaştır)
4. **Sözleşme:** yeni alan / hata kodu var mı, eski istemci bozulur mu (Hyrum)?
5. **Testler:** hangilerinin beklenen değeri, hangilerinin yalnızca kurulumu değişir?
6. **Karar:** ADR gerekir mi? Hangi eski kararın gerekçesi geçersizleşir (Chesterton'un çiti)?
