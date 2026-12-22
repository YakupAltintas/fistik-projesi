# Mutasyon testi sonucu

Öldü **80** · Yaşadı **18** · Geçersiz 2 · Skor **%81.6** (öldü / (öldü + yaşadı))

| # | Dosya:satır | Tür | Değişiklik | Sonuç | İlk yakalayan test |
|---|---|---|---|---|---|
| 1 | avans.py:23 | sabit | `"50000.00" -> "50000.001"` | YAŞADI |  |
| 2 | avans.py:46 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_sozlesme_hatalari.py::test_avans_istek_kimligi_eksik |
| 3 | avans.py:52 | raise-sil | `raise -> pass` | YAŞADI |  |
| 4 | avans.py:55 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_avans.py::test_ac18_avans_siniri[sifir] |
| 5 | avans.py:78 | karşılaştırma | `Gt -> GtE` | ÖLDÜ | tests/kabul/test_avans.py::test_ac18_avans_siniri[tam-sinir] |
| 6 | avans.py:79 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_avans.py::test_ac18_avans_siniri[sinir+0.01] |
| 7 | avans.py:86 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s06_birden_cok_acik_avans_hak_edisi_asinca |
| 8 | avans.py:88 | karşılaştırma | `Lt -> LtE` | YAŞADI |  |
| 9 | avans.py:45 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 10 | avans.py:45 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 11 | avans.py:54 | karşılaştırma | `LtE -> Lt` | ÖLDÜ | tests/kabul/test_avans.py::test_ac18_avans_siniri[sifir] |
| 12 | avans.py:54 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 13 | avans.py:77 | ad | `.topla -> .cikar` | ÖLDÜ | tests/kabul/test_avans.py::test_ac18_avans_siniri[sinir+0.01] |
| 14 | avans.py:98 | karşılaştırma | `LtE -> Lt` | YAŞADI |  |
| 15 | avans.py:51 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 16 | avans.py:63 | ad | `.topla -> .cikar` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 17 | avans.py:81 | sabit | `0 -> 1` | YAŞADI |  |
| 18 | avans.py:100 | ad | `min -> max` | ÖLDÜ | tests/kabul/test_eszamanlilik.py::test_inv05_eszamanli_odeme_ve_avans[0] |
| 19 | avans.py:101 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm2_05_kapanan_avanstan_mahsup_yapilmaz |
| 20 | avans.py:103 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s06_birden_cok_acik_avans_hak_edisi_asinca |
| 21 | avans.py:104 | ad | `.topla -> .cikar` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm2_05_kapanan_avanstan_mahsup_yapilmaz |
| 22 | fiyat.py:35 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_sozlesme_hatalari.py::test_gecersiz_tarih[2026-13-01] |
| 23 | fiyat.py:42 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_fiyat.py::test_ac12_fiyat_sinirlari[sifir] |
| 24 | fiyat.py:84 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_girilen_fiyat_okunur |
| 25 | fiyat.py:85 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_fiyati_olmayan_gun |
| 26 | fiyat.py:41 | karşılaştırma | `LtE -> Lt` | ÖLDÜ | tests/kabul/test_fiyat.py::test_ac12_fiyat_sinirlari[sifir] |
| 27 | fiyat.py:41 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 28 | fiyat.py:55 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_fiyat.py::test_ac13_eksik_sinif_fiyati |
| 29 | fiyat.py:72 | karşılaştırma | `LtE -> Lt` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 30 | fiyat.py:86 | sabit | `1 -> 2` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_girilen_fiyat_okunur |
| 31 | fiyat.py:54 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 32 | hakedis.py:17 | sabit | `"0.02" -> "0.021"` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm2_05_kapanan_avanstan_mahsup_yapilmaz |
| 33 | hakedis.py:28 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm2_05_kapanan_avanstan_mahsup_yapilmaz |
| 34 | kalite.py:40 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_sozlesme_hatalari.py::test_gecersiz_sinif[DORDUNCU] |
| 35 | kalite.py:33 | raise-sil | `raise -> pass` | YAŞADI |  |
| 36 | kalite.py:34 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 37 | kalite.py:32 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 38 | kalite.py:38 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 39 | odeme.py:42 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[ODENDI-x-ode] |
| 40 | odeme.py:48 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s06_birden_cok_acik_avans_hak_edisi_asinca |
| 41 | odeme.py:50 | sabit | `0 -> 1` | YAŞADI |  |
| 42 | odeme.py:54 | raise-sil | `raise -> pass` | YAŞADI |  |
| 43 | para.py:19 | sabit | `"0.01" -> "0.011"` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 44 | para.py:20 | sabit | `"0.1" -> "0.11"` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-duzelt] |
| 45 | para.py:21 | sabit | `"0" -> "01"` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 46 | para.py:40 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 47 | para.py:17 | sabit | `100 -> 101` | YAŞADI |  |
| 48 | para.py:17 | ad | `ROUND_HALF_UP -> ROUND_HALF_EVEN` | GEÇERSİZ | sunucu açılmadı |
| 49 | para.py:34 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 50 | para.py:34 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 51 | para.py:51 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 52 | para.py:85 | karşılaştırma | `Eq -> NotEq` | YAŞADI |  |
| 53 | para.py:58 | ad | `ROUND_HALF_UP -> ROUND_HALF_EVEN` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 54 | para.py:81 | ad | `ROUND_HALF_UP -> ROUND_HALF_EVEN` | GEÇERSİZ | sunucu cevap vermedi |
| 55 | stok.py:19 | ad | `.topla -> .cikar` | ÖLDÜ | tests/kabul/test_duzeltme.py::test_ac26_duzeltme_ve_iz |
| 56 | stok.py:24 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_duzeltme.py::test_ac26_duzeltme_ve_iz |
| 57 | stok.py:35 | ad | `.topla -> .cikar` | ÖLDÜ | tests/kabul/test_kalite.py::test_ac15_ret_degersiz_stoka_girmez |
| 58 | takvim.py:31 | karşılaştırma | `Eq -> NotEq` | YAŞADI |  |
| 59 | takvim.py:36 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 60 | takvim.py:36 | karşılaştırma | `NotEq -> Eq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 61 | takvim.py:46 | değil-kaldır | `not x -> x` | ÖLDÜ | ? |
| 62 | takvim.py:46 | değil-kaldır | `not x -> x` | ÖLDÜ | ? |
| 63 | takvim.py:15 | sabit | `3 -> 4` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_v04_gun_siniri_turkiye_saati[tr-23.30] |
| 64 | takvim.py:36 | sabit | `10 -> 11` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 65 | teslimat.py:96 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-ode] |
| 66 | teslimat.py:103 | raise-sil | `raise -> pass` | YAŞADI |  |
| 67 | teslimat.py:106 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_teslimat.py::test_ac05_agirlik_sinirlari[hassas] |
| 68 | teslimat.py:116 | karşılaştırma | `LtE -> Lt` | ÖLDÜ | tests/kabul/test_sozlesme_hatalari.py::test_oncelik_girdi_hatasi_durum_hatasindan_once[REDDEDILDI] |
| 69 | teslimat.py:117 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_degismezler.py::test_degismezler_rastgele_islem_dizisi |
| 70 | teslimat.py:133 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_sozlesme_hatalari.py::test_oncelik_kaynak_yok_girdi_hatasindan_once |
| 71 | teslimat.py:154 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 72 | teslimat.py:172 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-duzelt_gerekcesiz] |
| 73 | teslimat.py:192 | sabit | `0 -> 1` | YAŞADI |  |
| 74 | teslimat.py:214 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[SINIFLANDIRILDI_DEGERSIZ-x-ode] |
| 75 | teslimat.py:105 | karşılaştırma | `Lt -> LtE` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 76 | teslimat.py:105 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 77 | teslimat.py:115 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-duzelt] |
| 78 | teslimat.py:171 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-duzelt] |
| 79 | teslimat.py:171 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-duzelt] |
| 80 | teslimat.py:178 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_duzeltme.py::test_ac26_duzeltme_ve_iz |
| 81 | teslimat.py:202 | sabit | `1 -> 2` | YAŞADI |  |
| 82 | teslimat.py:102 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI-x-sinif_ver] |
| 83 | teslimat.py:142 | sabit | `0 -> 1` | YAŞADI |  |
| 84 | teslimat.py:179 | ad | `.cikar -> .topla` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[SINIFLANDIRILDI-x-duzelt] |
| 85 | teslimat.py:194 | karşılaştırma | `NotIn -> In` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[TARTILDI_FIYATSIZ-x-fiyat_bagla] |
| 86 | teslimat.py:196 | karşılaştırma | `Eq -> NotEq` | YAŞADI |  |
| 87 | teslimat.py:177 | karşılaştırma | `Eq -> NotEq` | ÖLDÜ | tests/kabul/test_durum_makinesi.py::test_dm1_gecis_tablosu[SINIFLANDIRILDI-x-duzelt] |
| 88 | uretici.py:35 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_uretici.py::test_ac03_tc_bicimi[bos] |
| 89 | uretici.py:37 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_uretici.py::test_ac03_tc_bicimi[10-hane] |
| 90 | uretici.py:45 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s01_ad_ve_telefon_zorunlu[bos-ad] |
| 91 | uretici.py:47 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s01_ad_ve_telefon_zorunlu[bos-telefon] |
| 92 | uretici.py:51 | raise-sil | `raise -> pass` | YAŞADI |  |
| 93 | uretici.py:63 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_s01_ad_ve_telefon_zorunlu[bos-ad] |
| 94 | uretici.py:70 | raise-sil | `raise -> pass` | ÖLDÜ | tests/kabul/test_mutasyon_bosluklari.py::test_olmayan_ureticinin_teslimatlari |
| 95 | uretici.py:29 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 96 | uretici.py:29 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 97 | uretici.py:36 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 98 | uretici.py:36 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
| 99 | uretici.py:55 | raise-sil | `raise -> pass` | YAŞADI |  |
| 100 | uretici.py:34 | değil-kaldır | `not x -> x` | ÖLDÜ | tests/kabul/test_avans.py::test_ac17_avans_acik_avansi_artirir |
