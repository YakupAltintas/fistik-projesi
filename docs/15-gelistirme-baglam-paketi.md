# Geliştirme Bağlam Paketi ve Görev Ayrıştırması (Hafta 10)

**Hocanın kuralı (H10-S27):** "Spesifikasyonunuzu ve arayüz sözleşmesini agent'a verin; ürünü geliştirsin. Doğrulama bağımsız kalır: beklenen sonuçlar spesifikasyondan gelir; agent'ın koduna göre değiştirilmez."

**Bağlam mühendisliği (H13-S8/S9):** Agent'a işi doğru yapması için gereken bilgi verilir; **fazlası verilmez**. Fazla bilgi, önemli bilgiyi gömer.

---

## 1. Roller (tek kişilik projede)

| Rol | Kim | Ne yapar? | Ne yapamaz? |
|---|---|---|---|
| **Geliştirici agent** | Ayrı bir agent oturumu | `src/` altındaki ürün kodunu ve `tests/birim/` altındaki kendi birim testlerini yazar | `tests/kabul/`, `docs/`, `pytest.ini`, `requirements-test.txt` dosyalarına **dokunamaz** |
| **Doğrulayıcı** | Ben (proje sahibi) ve doğrulama oturumu | Kabul paketini sisteme karşı koşar, kırılan testi sınıflandırır (spesifikasyon / test / ürün), onay noktalarında kodu inceler | Testteki beklenen değeri koda göre değiştiremez |
| **Belirtici** | Ben | Spesifikasyonu ve ADR'leri günceller | — |

Rol değişimi (H10): Hafta 9'a kadar belirtici olarak spesifikasyonu yazdım; şimdi doğrulayıcıyım. Tek kişide değişimin anlamı: kodu ben yazmıyorum, agent yazıyor; ben yalnızca kanıta bakıyorum.

**Testlere dokunulmadığının kanıtı:** Geliştirme başlamadan önce kabul paketindeki 15 dosyanın SHA-256 özeti alındı; geliştirmeden sonra yeniden hesaplanıp karşılaştırılır ([16](16-gelistirme-gunlugu.md)). Hafta 12'de bu denetim CI hattında "test dosyası kapısı" olacak.

---

## 2. Bağlam paketi (agent'a verilenler)

| Verilen | Neden? | Nereden? |
|---|---|---|
| Görev ve kabul kriterleri (sınır satırları dahil) | "Bitti"nin tanımı | [06](06-kabul-kriterleri.md) |
| Çalışma varsayımları | Açık belirsizliklerde hangi yorumun kullanılacağı | [00](00-calisma-varsayimlari.md) |
| Durum makineleri ve veri tipleri | Kuralın kesin hâli | [08](08-durum-makineleri.md) |
| Değişmezler ve işlem sözleşmeleri | Ön/son koşullar, dokunulmayanlar | [09](09-sozlesmeler-degismezler.md) |
| Modül listesi (gizlenen kararlar) ve arayüzler | Değişikliğin adresi | [10](10-moduller.md) |
| Mimari ve sınır kuralları | Merkez dış dünyayı bilmez | [11](11-mimari-ve-kalite.md) §2 |
| Arayüz sözleşmesi taslağı | Dışarıya verilen söz | [12](12-c4-ve-arayuz.md) §4–5 |
| ADR-001 … ADR-008 | Kararların nedeni (Chesterton'un çiti) | [adr/](adr/README.md) |
| Kabul testleri ve kısıt: "test dosyalarını değiştirme" | Regresyon ve dürüstlük | [../tests/kabul/](../tests/kabul/) |

**Verilmeyenler:** belirsizlik kaydının tamamı, müşteri soruları, paydaş belgesi, ders slaytları, bu konuşmanın geçmişi.

---

## 3. Görev ayrıştırması (H13-S10)

Her görev **tek başına doğrulanabilir**: bittiğini gösteren testler yazılı. Sıra Hafta 8'deki ilk dilime göre (tart → sınıf ver → öde).

| No | Görev | Modüller | "Bitti" kanıtı | Özerklik (H13-S12) |
|---|---|---|---|---|
| G-1 | İskelet: proje yapısı, M-12 Para ve Ağırlık, M-11 Takvim, K-05 Saat, K-04 SQLite deposu, test kancaları | M-11, M-12, K-04, K-05 | `tests/birim` (agent'ın), sunucu açılıyor, `/_test/sifirla` çalışıyor | 3 · Görev |
| G-2 | Üretici kaydı | M-01, K-01 | `test_uretici.py` | 3 · Görev |
| G-3 | Günlük fiyat ve tartım | M-02, M-03, K-01 | `test_teslimat.py`, `test_fiyat.py` | 3 · Görev |
| G-4 | Kalite sınıflandırması ve stok | M-02, M-04, M-08 | `test_kalite.py` | 3 · Görev |
| G-5 | Avans | M-06 | `test_avans.py` | 2 · Eşli — para kuralı |
| G-6 | Ödeme (bölünmez, çift ödemesiz) | M-05, M-07 | `test_odeme.py` | **1–2 · Para kuralı: insan onayı** |
| G-7 | Tartım düzeltme ve iz kaydı | M-02, M-08 | `test_duzeltme.py`, `test_durum_makinesi.py`, `test_degismezler.py`, `test_hyrum.py` | 3 · Görev |
| — | Raporlama (M-09), Yetki (M-10), Kantar (K-02), Banka (K-03) | | Kabul kriteri yok → **şimdilik yapılmaz** | |

## 4. İnsan onay noktaları (H13-S11)

Agent bu adımlardan önce durmaz ama **sonuçları ben ayrıca incelerim**; onaylamadan "bitti" sayılmaz:

1. **Para hesabı** (M-05, M-06, M-07): `float` kullanılmış mı, yuvarlama yarım yukarı mı, kesinti sırası V-12'ye uygun mu?
2. **Ödemenin bölünmezliği** (ADR-004): tek işlem mi, benzersizlik kısıtı var mı?
3. **Test dosyaları:** özetler değişmemiş olmalı.
4. **Veritabanı şeması:** kişisel veri (TC) dışarıya yazılıyor mu?
5. **Yeni bağımlılıklar:** her paket adı elle doğrulanır (slopsquatting, H15).

## 5. Agent'a verilen kısıtlar (birebir)

1. `tests/kabul/`, `docs/`, `pytest.ini`, `requirements-test.txt` dosyalarını **değiştirme, silme, yeniden adlandırma**. Bir test sana yanlış görünüyorsa değiştirme; raporunda hangi test, neden yanlış, spesifikasyonda hangi satıra dayandığını yaz.
2. Test girdilerine özel koşul yazma (ör. "net 12,5 ise …"). Kural, spesifikasyondaki genel kuraldır.
3. Para ve ağırlık için `float` kullanma; `Decimal` kullan (ADR-006).
4. Merkez modüller (`src/fistik/merkez/`) `fastapi`, `sqlite3`, `datetime.now` gibi dış dünyayı import etmez; bunlar kenardadır (ADR-001).
5. `utils`, `yardimci`, `ortak` adlı modül açma (H7).
6. Spesifikasyonda olmayan bir davranış gerekiyorsa uydurma; varsayımını raporunda "VARSAYIM:" diye yaz.
7. Yalnızca `fastapi`, `uvicorn`, `pydantic` (ve standart kütüphane) kullan; başka bir paket gerekiyorsa önce sor.
