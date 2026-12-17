# Test planı – VisionGuard (IEEE 829)

| Alan | Değer |
| --- | --- |
| Plan kimliği | VG-TP-001 |
| Sürüm | 0.1 (taslak, resmi gözden geçirme bekliyor) |
| Hazırlayan | Kişi A (test süreci sahibi) |
| Gözden geçirme | `docs/review_log.md` |

## 1. Giriş

VisionGuard, MiniMarket demo uygulamasının ekran görüntülerini Selenium WebDriver ile alıp onaylı baseline
görüntülerle karşılaştıran bir görsel regresyon test aracıdır. Klasik karşılaştırma (piksel farkı, SSIM, maskeleme)
farkı bulur; yapay zekâ görü modeli farkın gerçek hata mı, zararsız gürültü mü, kasıtlı değişiklik mi olduğunu
sınıflandırır. Bu plan hem MiniMarket'in görsel testini hem de VisionGuard'ın kendi kodunun testini kapsar.

**Hipotez:** Yapay zekâ katmanı, hiçbir gerçek hatayı kaçırmadan (recall = 1,0) yanlış alarm oranını belirgin
biçimde düşürür. 15 durumluk doğru cevaplı sette (`scenarios.yaml`) klasik yöntemle karşılaştırılarak ölçülür.

## 2. Test öğeleri

| Öğe | Sürüm / konum | Seviye |
| --- | --- | --- |
| MiniMarket: ana sayfa, ürün listesi, ürün detayı, giriş | `demo_app/` | Sistem |
| VisionGuard bileşenleri: yakalama, karşılaştırma, karar, sınıflandırıcılar, olay, rapor, değerlendirme | `visionguard/` | Bileşen, tümleştirme |
| Doğru cevap seti (15 durum) | `scenarios.yaml` | Kabul |

## 3. Test edilecek özellikler

1. Dört sayfanın baseline'a göre görsel regresyonu (her değişiklikte tüm sayfalar).
2. 11 senaryonun klasik yöntemle tespit edilmesi; temiz sayfaların PASS olması.
3. Bilinen dinamik alanların (footer saati) maskelenmesi.
4. Karar tablosunun (K1–K6) doğru sonuç vermesi.
5. Yapay zekâ sınıflandırıcılarının şemaya uygun çıktı üretmesi ve hata durumunda kural tabanlı yedeğe düşmesi.
6. Olay raporlarının açılması, güncellenmesi ve onay testiyle kapanması (durum geçişleri).
7. HTML raporun klasik ve nihai kararı yan yana göstermesi.

## 4. Test edilmeyecek özellikler

| Özellik | Gerekçe |
| --- | --- |
| Ödeme akışının işlevselliği | Uygulamada ödeme yok; kapsam dışı. |
| Yük altında performans | Görsel test aracıdır; yalnızca YZ çağrı gecikmesi ölçülür. |
| Chrome dışındaki tarayıcılar | Kabul edilen risk; tek ve sabit sürümlü tarayıcı imajı kullanılır. |
| Mobil cihazlar | Kapsam dışı. |

## 5. Yaklaşım

- **Risk temelli:** En riskli sayfa (ürün detayı, "Sepete ekle") ilk sırada ve en sıkı eşikle test edilir
  (SSIM ≥ 0,997, fark oranı ≤ %0,005; diğer sayfalar 0,995 ve %0,01).
- **Otomatik regresyon:** Her PR'da CI tüm testleri ve onaylı baseline'lara karşı görsel koşuyu çalıştırır.
- **Veri güdümlü:** Senaryolar ve doğru cevaplar `scenarios.yaml`'dadır; tek parametrik test hepsini koşar.
- **Test seviyeleri:** bileşen (`tests/unit`), tümleştirme (`tests/integration`, sahte tarayıcı ve sahte YZ),
  sistem (`tests/system`, gerçek Chrome), kabul (değerlendirme setinin çıkış kriterleriyle yorumlanması).
- **Test tasarım teknikleri:** eşdeğer parçalama, sınır değer analizi, karar tablosu, durum geçişi, hata
  tahminleme ve keşifsel test (ayrıntı: `docs/test_design.md`).
- **Bağımsızlık:** Doğru cevapları yapay zekâ kodunu yazmayan Kişi A belirler.

## 6. Geçti / kaldı kriterleri

| Seviye | Geçti kriteri |
| --- | --- |
| Görsel (sayfa) | Nihai karar PASS. WARN insan kararı ister; FAIL olay raporu açar. |
| Bileşen / tümleştirme | Tüm pytest testleri yeşil. |
| Proje (çıkış) | Aşağıdaki çıkış kriterlerinin tamamı. |

**Giriş kriterleri:** uygulama ayakta; baseline'lar iki kişi tarafından onaylı; birim testleri yeşil; lint temiz;
test planı resmi gözden geçirmeden geçmiş.

**Çıkış kriterleri:**

1. 15 durumun tamamı koşuldu.
2. YZ hattında recall = 1,0 ve yanlış alarm oranı ≤ %10.
3. Açık kritik veya büyük olay yok.
4. İfade kapsaması ≥ %80, dal kapsaması ≥ %70.
5. Tüm fonksiyonlarda v(G) ≤ 10.

## 7. Askıya alma ve devam kriterleri

- **Askıya alma:** Aynı sayfanın iki ardışık temiz yakalaması farklıysa ortam kararsızdır; koşu durdurulur
  (`baseline` komutu bunu otomatik denetler).
- **Ortam hatası:** `TimeoutException`, ağ hatası gibi Selenium istisnaları ürün kusuru değil ortam sorunu olarak
  raporlanır (çıkış kodu 2); farklı boyutlu baseline gibi yapılandırma hataları da kod 2 ile biter.
- **Devam:** Ortam düzeltildikten sonra baseline yeniden alınır ve iki kişi onaylar.

## 8. Test çıktıları

Test planı, test tasarımı, gözden geçirme kaydı, HTML raporlar (`reports/run-*/report.html`), olay raporları
(`reports/incidents/`), JUnit test günlüğü (`reports/junit.xml`), kapsama raporu, `docs/metrics.md`,
keşifsel test notu ve `docs/test_summary_report.md`.

## 9. Test görevleri ve takvim

Kilometre taşları temel test sürecini izler:

| Aşama | Etiket | Test süreci adımı | Bitti kriteri |
| --- | --- | --- | --- |
| M0 | v0.1 | Planlama ve kontrol | Test planı resmi gözden geçirmeden geçti |
| M1 | v0.2 | Analiz ve tasarım | İki ardışık yakalama birebir aynı; 4 baseline onaylı |
| M2 | v0.3 | Geliştirme (klasik motor) | Klasik yöntem 6 hatanın tamamını yakalar, temiz sayfalar PASS |
| M3 | v0.4 | Geliştirme ve çalıştırma (YZ, rapor) | Anahtarsız rapor üretilir; zararsız ve kasıtlı senaryolar YZ ile beklenen karara ulaşır |
| M4 | v1.0 | Çıkış kriterleri, raporlama, kapatma | Çıkış kriterleri sağlanır veya sapmalar özet raporda gerekçelendirilir |

## 10. Test ortamı

- Docker Compose: `app` (MiniMarket, ağ adı `minimarket`), `selenium` (`selenium/standalone-chrome:4.55.0-20261212`,
  Chrome 159), `visionguard` (CLI ve testler).
- Pencere 1280×1024, ölçek 1, animasyonlar kapalı, başsız (headless) Chrome.
- Baseline klasörü ortam adını taşır: `baselines/docker-chrome-1280x1024/`. Docker'sız yerel koşular
  `baselines/local-chrome-1280x1024/` klasörünü kullanır (git'e girmez).
- Ortam sürümleri (Chrome sürümü, sağlayıcı) her HTML raporun başlığına yazılır.

## 11. Sorumluluklar

| Rol | Kişi |
| --- | --- |
| Test planı, risk tablosu, doğru cevaplar, özet rapor; gözden geçirme moderatörü | Kişi A |
| Yakalama, karşılaştırma, karar tablosu, sistem testleri, CI | Kişi B |
| Sınıflandırıcılar, olay yönetimi, rapor, değerlendirme ve metrikler | Kişi C |

## 12. Riskler ve önlemler

Öncelik = olasılık × etki (1–5 ölçeği).

| Risk | Tür | Olasılık | Etki | Öncelik | Önlem |
| --- | --- | --- | --- | --- | --- |
| Ürün detayında "Sepete ekle" görünmez olur | Ürün | 3 | 5 | 15 | Sayfa ilk sırada ve en sıkı eşikle test edilir |
| API kotası veya internet demo sırasında kesilir | Proje | 3 | 4 | 12 | Kural tabanlı yedek mod ve önceden üretilmiş yedek rapor |
| YZ gerçek bir hatayı zararsız sayıyor (yanlış negatif) | Ürün | 2 | 5 | 10 | Güven 0,70'in altındaysa WARN; recall bir çıkış kriteridir |
| Headless tarayıcı farklı render ediyor (prob etkisi) | Proje | 3 | 3 | 9 | Baseline ve test aynı ortamda, aynı ayarlarla alınır |
| Bir ekip üyesinin işi gecikiyor | Proje | 3 | 3 | 9 | Ortak veri yapıları M1'de sabitlenir, herkes sahte veriyle paralel ilerler |
| Dinamik içerik yanlış alarm üretiyor | Ürün | 4 | 2 | 8 | Bilinen alanlar maskelenir, kalanını YZ ayırır |
| Konteyner adı `app`, `.app` HSTS alan adıyla çakışıp Chrome'u HTTPS'e zorluyor | Proje | 5 | 3 | 15 | Gerçekleşti ve giderildi: uygulama `minimarket` ağ adıyla açılır |

## 13. Gereksinim → test izlenebilirliği

| Gereksinim | Test(ler) |
| --- | --- |
| G1 Karşılaştırma ekran görüntüsüyle yapılır (piksel, SSIM, kutular) | `tests/unit/test_compare.py` |
| G2 Eşikler: SSIM 0,995, fark oranı %0,01, güven 0,70 | `test_compare.py::test_ssim_threshold_boundaries`, `test_diff_ratio_threshold_boundaries`, `test_decision.py::test_confidence_threshold_boundaries` |
| G3 Farklı boyutlu görüntüler anlaşılır hata verir | `test_compare.py::test_different_sizes_give_clear_error` |
| G4 Karar tablosu K1–K6 | `tests/unit/test_decision.py` (kural başına bir test) |
| G5 Fark 3/3 tekrarlanmazsa kararsız (WARN) | `tests/integration/test_pipeline.py::test_flaky_difference_is_warn_without_ai` |
| G6 Sağlayıcı hata verirse kural tabanlı yedek | `test_classifiers.py::test_fallback_to_rule_based_on_error`, `test_pipeline.py::test_provider_error_falls_back_to_rule_based` |
| G7 YZ çıktısı şemaya uyar, red ve geçersiz JSON yakalanır | `tests/unit/test_classifiers.py` |
| G8 Olay yaşam döngüsü ve kopya olay açılmaması | `tests/unit/test_incident.py` |
| G9 Rapor klasik ve nihai kararı yan yana gösterir | `tests/unit/test_report.py`, `test_pipeline.py::test_report_for_mixed_run` |
| G10 Her senaryo doğru sayfada doğru CSS sınıfını ekler | `tests/unit/test_demo_app.py` |
| G11 Klasik yöntem 11 senaryoyu yakalar, temiz sayfalar PASS | `tests/system/test_visual_regression.py::test_classic_engine_detects_every_scenario` |
| G12 Sayfalar onaylı baseline ile uyumlu (regresyon) | `test_visual_regression.py::test_page_matches_approved_baseline` |
| G13 Onay testi olayı kapatır; `approve` baseline'ı günceller | `test_visual_regression.py::test_cli_baseline_run_and_confirmation_test` |
| G14 Metrikler (TP, FP, recall, FPR...) doğru hesaplanır | `tests/unit/test_evaluate.py` |
| G15 Ortam ve yapılandırma hataları çıkış kodu 2 ile, traceback'siz bildirilir | `test_cli.py::test_environment_and_configuration_errors_exit_with_2` |
| G16 FAIL olan sayfa yalnızca `--force` ile onaylanır | `test_cli.py::test_approve_refuses_failed_page_without_force` |
| G17 Bilinmeyen senaryo adı reddedilir | `test_visual_regression.py::test_unknown_scenario_name_is_rejected` |

## 14. Onaylar

| Rol | Ad | Tarih | İmza |
| --- | --- | --- | --- |
| Moderatör | | | |
| Yazar | | | |
| Gözden geçiren | | | |
