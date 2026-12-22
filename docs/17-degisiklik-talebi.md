# Değişiklik Talebi: Hazırlık, Etki Analizi Şablonu ve Prova (Hafta 11)

> ⚠️ **Hocanın gerçek değişiklik talebi henüz elimizde değil.** Hoca belgeyi Hafta 11 Ders 2'nin son 8 dakikasında dağıtıyor (H11-S27). Proje notunun **%15'i** bu talebin nasıl karşılandığına bağlı.
> Bu dosyada iki şey var: (1) talep geldiği gün doldurulacak şablon, (2) hocanın slayt notundaki **örnek talep** ile bir prova. Prova yalnızca analizdir; **ürüne ve testlere dokunulmadı**.

## 0. Hocanın beş adımı (H11-S27)

| Adım | Ne? | Bizde nerede? |
|---|---|---|
| 1. Etki analizi | Hangi gereksinimler, kabul kriterleri, durum makineleri, modüller, sözleşme ve testler etkileniyor? | §1 şablonu |
| 2. Karar kaydı | Değişikliği nasıl karşılayacağımızı bir ADR'ye yaz | `adr/ADR-010-…` (talep gelince) |
| 3. **Önce spesifikasyon** | Spesifikasyonu ve testleri, ürüne dokunmadan **önce** güncelle | docs/00, 06, 08, 09, 12 + `tests/kabul` |
| 4. Sonra ürün | Güncel spesifikasyonu agent'a ver | [15](15-gelistirme-baglam-paketi.md) bağlam paketi, yeni G-x görevi |
| 5. Regresyon | Eski testlerin hâlâ geçtiğini doğrula | `python scripts/kabul_kos.py -q` + §4 taban çizgisi |

Hocanın uyarısı: Agent'a "şunu da ekle" deyip geçmek, Hafta 11'de konuşulan bütün tehlikeleri (testleri kandırma, Goodhart) davet eder.

---

## 1. Etki analizi şablonu

Talep gelince her satır doldurulur. "Etkilenmiyor" da bir cevaptır ve gerekçesi yazılır.

| Katman | Soru | Etkileniyor mu? | Nasıl? | Dosya / kimlik |
|---|---|---|---|---|
| Talep metni | Talepte hangi belirsizlikler var? (Hafta 4'teki 6 tür) | | | yeni B-xx satırları → [01](01-belirsizlik-kaydi.md) |
| Çalışma varsayımları | Hangi V-xx geçersizleşiyor? | | | [00](00-calisma-varsayimlari.md) |
| Kullanım senaryoları | Hangi UC'nin ana / alternatif akışı değişiyor? | | | [05](05-kullanim-senaryolari.md) |
| Kabul kriterleri | Hangi AC değişiyor, hangileri ekleniyor? Sınır satırları? | | | [06](06-kabul-kriterleri.md) |
| Durum makineleri | Yeni durum ya da geçiş var mı? Yeni "?" hücresi? | | | [08](08-durum-makineleri.md) |
| Değişmezler ve sözleşmeler | Hangi INV / S-xx değişiyor? | | | [09](09-sozlesmeler-degismezler.md) |
| Modüller | Kaç modül değişiyor? Hafta 7 tahmini (D-x) ile karşılaştır | | | [10](10-moduller.md) §4 |
| Arayüz sözleşmesi | Yeni alan, hata kodu, uç nokta? Eski istemciler bozulur mu (Hyrum)? | | | [12](12-c4-ve-arayuz.md) §4–5 |
| Kabul testleri | Hangi testlerin **beklenen değeri** değişiyor, hangilerinin yalnızca **kurulumu**? | | | `tests/kabul/` |
| ADR'ler | Hangi kararın gerekçesi geçersizleşiyor? (Chesterton'un çiti) | | | [adr/](adr/README.md) |
| Kalite senaryoları | Performans, güvenlik vb. etkileniyor mu? | | | [07](07-kalite-senaryolari.md) |

---

## 2. Prova: hocanın örnek talebi

> **Örnek talep (H11-S27 eğitmen notu):** "Artık kalite sınıfına göre farklı avans oranı uygulanacak."

### 2.1 Önce belirsizlik avı (Hafta 4'ü talebin kendisine uygula)

Tek cümle, en az üç farklı sistem demek olabiliyor:

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Müşteriye soru |
|---|---|---|---|---|---|
| B-41 | "avans oranı" | Muğlaklık | (a) **Avans sınırı** teslim edilmiş ama ödenmemiş ürünün değerinin sınıfa göre bir yüzdesi (ör. 1. sınıf %40, 2. sınıf %30, 3. sınıf %20). (b) **Ödemede düşülen** avans, hak edişin sınıfa göre bir yüzdesi. (c) Sınıfa göre sabit bir avans **tutarı**. | (a)'yı seçer ve oranları uydurur | "Avans oranı" derken neyin yüzdesini kastediyorsunuz: verilebilecek avansın üst sınırını mı, ödemede düşülecek miktarı mı? |
| B-42 | "kalite sınıfına göre" | Eksiklik | Bugün avans **teslimattan bağımsız** veriliyor (V-11). Henüz teslimat yokken sınıf da yok. | Teslimatsız avansı sessizce yasaklar | Hiç ürün getirmemiş üreticiye avans verilebilecek mi? Verilecekse hangi oran geçerli? |
| B-43 | "uygulanacak" | Zaman | (a) Yalnızca yeni avanslara. (b) Açık avanslara da (bugün sınırı aşan üreticiler ne olacak?). | (b) | Bugün açık avansı yeni sınırın üstünde kalan üreticiye ne olacak? |
| B-44 | (yok) | Sınır | Tam oranda (ör. tam %40) avans verilebilir mi? Reddedilen teslimat (Ret) sınıfsız; oranı 0 mı? | ≤ alır, Ret'i unutur | Tam sınırdaki tutar kabul mü? Ret alan teslimat avansa sayılır mı? |
| B-45 | (yok) | Gönderim | Sınıflandırılmamış (Tartıldı) teslimat avansa sayılır mı? | Sayar | — |

Yorum (a) en olası olanı (hocanın sözlü savunma örneği D-7 de "avans, teslimat değerinin %40'ını geçemez"). Provanın geri kalanı **(a)**'ya göre yapıldı.

### 2.2 Etki analizi (yorum a)

| Katman | Etkileniyor mu? | Nasıl? |
|---|---|---|
| Varsayımlar | **Evet** | V-11 değişir: "açık avans ≤ Σ (sınıflandırılmış, ödenmemiş teslimat değeri × oran[sınıf])". 50.000 TL sabit sınırı kalkar mı, ikisi birlikte mi uygulanır? → B-41'e ek soru |
| Senaryolar | **Evet** | UC-05'e alternatif akış: "teminat yetersiz". UC-06 değişmez |
| Kabul kriterleri | **Evet** | AC-17, AC-18 yeniden yazılır (Verilen'e sınıflandırılmış teslimat eklenir); yeni sınır tablosu: 1. sınıf 200.000 TL ödenmemiş → sınır 80.000,00 / 80.000,01 |
| Durum makineleri | **Kısmen** | DM-2 aynı. DM-1'de yeni soru: Sınıflandırıldı → Ödendi geçişi teminatı azaltır; açık avans teminattan büyük kalırsa? (yeni "?") |
| Değişmezler | **Evet** | INV-04 değişir: 0 ≤ açık avans ≤ teminat. Ödeme yapıldıkça teminat düştüğü için bu artık **her zaman** sağlanamayabilir → müşteri sorusu |
| Modüller | **Evet: 2** | M-06 (sınır kuralı) ve M-02'ye yeni bir sorgu ("üreticinin ödenmemiş sınıflandırılmış teslimatları"). Oran tablosu M-06'da kalır; M-04 sınıf listesini verir. **Hafta 7 tahmini D-1: 2 modül — kodla doğrulandı:** `merkez/avans.py` bugün yalnızca `uretici`'yi import ediyor, sınıf bilgisi için M-02'ye sorması gerekecek |
| Sözleşme | **Evet** | Hata kodu `AVANS_SINIRI_ASILDI` aynı kalabilir; cevaba `avansSiniri` alanı eklenmesi önerilir. Eski istemci için kırıcı değil (yalnızca ekleme) |
| Kabul testleri | **Evet — kurulumda çok, beklenende az** | Avansa dokunan 9 test dosyasında 38 çağrı var. Çoğu (ör. ödeme karar tablosu K1–K4) avansı teslimatsız veriyor; yorum (a)'da bu kurulum **geçersizleşir**. Beklenen değerler (4.900 / 5.100 vb.) değişmez, yalnızca "Verilen" adımına teminat teslimatı eklenir. `test_avans.py` ve `test_eszamanlilik.py`'nin INV-04 testi **beklenen değerleriyle** yeniden yazılır |
| ADR | **Evet** | Yeni ADR-010; V-11'e dayanan ADR yok. ADR-004 (bölünmezlik) önemli: avans sınırı artık başka tablolara (teslimat) bakıyor, aynı yazma işleminde okunmalı |
| Kalite | Hayır | Performans: avans başına bir toplam sorgusu, ihmal edilebilir |

**Parnas karşılaştırması:** Ürün kodunda 2 modül (+ API'de bir alan). Testlerde ise etki **geniş**: kurulum yardımcıları (`kurulum.avans_ver`) tek yerde toplandığı için değişiklik çoğunlukla `kurulum.py`'de kalır. Bu, test paketinin de modüler olmasının (Verilen adımlarının tek yerde olması) ödülü.

**Ders (testler için):** Testlerimizin çoğu avansı "teslimattan bağımsız" varsayımıyla (V-11) kuruyor. Bir varsayım değişince yalnızca o varsayımı sınayan testler değil, onu **kurulumda kullanan** testler de etkileniyor. Talep gelince önce `kurulum.py` güncellenecek.

---

## 3. Talep geldiği gün yapılacaklar (kontrol listesi)

1. Talep metnini olduğu gibi bu dosyaya `## 5. Gerçek talep` başlığıyla kopyala (tarih ile).
2. §2.1 gibi belirsizlik avı yap → yeni B-xx satırları; hocaya / müşteriye **yazılı** soru (müşteri saatleri bitti, H8).
3. §1 şablonunu doldur. Modül sayısını Hafta 7 tahminiyle karşılaştır.
4. ADR-010'u yaz (seçenekler, gerekçe, olumsuz sonuçlar).
5. **Önce** spesifikasyon (00, 06, 08, 09, 12) ve kabul testleri; yeni testler **kırmızı** olmalı (ürün henüz değişmedi). Kırmızı görmeden ürüne geçme.
6. Test dosyalarının yeni SHA-256 özetlerini al.
7. Bağlam paketine yeni G-x görevi ekle; ürünü ayrı agent oturumuna ver (yalnızca etkilenen modüller + ilgili belgeler).
8. Regresyon: `python scripts/kabul_kos.py -q` → eski testlerin hepsi (beklenen değeri değişenler hariç) geçmeli; `python scripts/mutasyon.py --dosya avans.py` ile değişen modülün mutasyon skoru.
9. Günlüğe ([16](16-gelistirme-gunlugu.md)) yeni tur olarak yaz.

## 4. Regresyon taban çizgisi (talepten önceki durum, 2026-12-08)

| Ölçüt | Değer |
|---|---|
| Kabul paketi | 168 test: **159 geçti**, 9 kasıtlı atlandı |
| Birim testleri (agent'ın) | 51/51 |
| Kapsam (kabul paketi, satır + dal) | **%94,0** (Hafta 11 başında %92,5) — ayrıntı [16](16-gelistirme-gunlugu.md) §7 |
| Mutasyon skoru (merkez modüller) | **%84,7** ham (83 öldü / 15 yaşadı / 2 geçersiz); eşdeğerler ve ölü kod çıkınca %98,8 — [16](16-gelistirme-gunlugu.md) §7 |
| Test dosyası özetleri | 19 dosya: [../tests/kabul_ozetleri.sha256](../tests/kabul_ozetleri.sha256) (`sha256sum -c` ile denetlenir; Hafta 12 CI kapısı) |
