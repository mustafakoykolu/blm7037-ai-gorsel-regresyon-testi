# Keşifsel test oturumu

| Alan | Değer |
| --- | --- |
| Tüzük (charter) | VisionGuard raporunu ve karar akışını, eşik sınırlarına yakın ve beklenmeyen girdilerle keşfet; yanlış PASS, anlaşılmaz hata ve yanıltıcı rapor çıktısı ara. |
| Planlanan süre | 60 dakika |
| Gerçekleşen süre | Yaklaşık 15 dakika (10:31–10:45), 7 deneme |
| Test eden | Claude Code (yapay zekâ kodlama asistanı), ekip adına; bulgular ekip tarafından gözden geçirilmeli |
| Tarih | 2026-12-17 |
| Ortam | Docker Compose, `docker-chrome-1280x1024`, Chrome 159; sağlayıcı `rule_based`, `gemini` ve `claude` (API anahtarı yok) |
| Sürüm | `feat/initial-implementation` dalı, commit `7ed922f` |

## Fikir listesi ve yapılanlar

| Fikir | Denendi mi? |
| --- | --- |
| Aynı sayfada birden fazla senaryo (`new_theme` + `overlap`) | Evet |
| Yanlış yazılmış senaryo adı, bilinmeyen sayfa adı | Evet |
| Pencere boyutu farklı bir baseline ile koşu (geçersiz parça) | Evet |
| Koşu sırasında senaryoyu açıp kapatmak (kararsız test beklenir) | Evet |
| API anahtarı yokken Gemini ve Claude sağlayıcısı (yedeğe düşme) | Evet |
| `approve` sonrası aynı senaryoyla yeniden koşmak | Evet |
| Raporu dar ekranda (700 px) açmak, kaydırıcıyı uçlara çekmek | Evet |
| Uygulama kapalıyken koşu (ortam hatası) | Evet |

## Notlar

| Zaman | Ne denendi | Gözlem | Bulgu |
| --- | --- | --- | --- |
| 10:32 | `run --scenarios new_theme,overlap --pages home` | SSIM 0,84, fark %19; FAIL (K3). Beklendiği gibi. | – |
| 10:32 | `run --scenarios missing_buton --pages detail` (yazım hatası) | Senaryo sessizce yok sayıldı, sayfa PASS. Kullanıcı hatanın yakalanmadığını sanabilir. | B4 |
| 10:32 | `run --pages anasayfa` | "Bilinmeyen sayfa" mesajı ve geçerli adlar. Beklendiği gibi. | – |
| 10:32 | Klasör ve rapor zamanları | `run-...-0732`; yerel saat 10:32. Konteyner UTC'de. | B8 |
| 10:33 | Betiği proje klasörü dışından çalıştırmak | Kurulu kopya (site-packages) kullanıldı; baseline yolu yanlış çözüldü. | B7 |
| 10:33 | 1280×1000 boyutlu baseline ile `run` | Anlaşılır mesajlı `ValueError` ama traceback; rapor yok; çıkış kodu 1 (görsel FAIL ile aynı). | B3 |
| 10:33 | Koşu sırasında senaryo 0,4 sn arayla açılıp kapandı | 2/3 tekrar → WARN (K2); YZ çağrılmadı. Beklendiği gibi. | – |
| 10:33 | `--pages detail,detail,detail` | Üç satır; görüntüler aynı dosya adına yazıldığı için ilk satır (WARN) son yakalamanın (PASS) görüntüsünü gösteriyor. | B6 |
| 10:34 | `--provider gemini`, anahtar yok | Kural tabanlıya düştü; raporda neden yazıyor. Beklendiği gibi. | – |
| 10:34 | `--provider claude`, anahtar yok | SDK `TypeError` fırlattı; yedeğe düşülmedi, komut çöktü. Demo B planını bozar. | B1 |
| 10:34 | `promo_text` → `approve home` → yeniden `run` | Onaydan sonra PASS; senaryo kapatılınca FAIL. Akış doğru. Ancak FAIL (K3) sayfa uyarısız onaylandı ve olay "onay testi geçti" diye kapandı. | B5 |
| 10:36 | Rapor 700 px genişlikte, kaydırıcı 0 ve 100 | Yatay taşma yok; kaydırıcı iki uçta doğru kırpıyor. | – |
| 10:37 | Uygulama konteyneri durdurulup `run` | 29 sn sonra `WebDriverException` traceback'i, çıkış kodu 1. Plan Selenium istisnalarının ortam sorunu (kod 2) olarak raporlanmasını istiyor. | B2 |

Denemeden sonra onaylı baseline'lar git'ten geri yüklendi.

## Bulunan olaylar

| No | Önem | Özet | Durum |
| --- | --- | --- | --- |
| B1 | Büyük | Claude anahtarsızken `TypeError` ile çöküyor, kural tabanlı yedeğe düşmüyor | Düzeltildi, test: `test_claude_without_credentials_raises_classifier_error` |
| B2 | Büyük | Uygulamaya ulaşılamayınca Selenium istisnası yakalanmıyor; çıkış kodu 1 (görsel FAIL ile karışıyor) | Düzeltildi, test: `test_environment_and_configuration_errors_exit_with_2` |
| B3 | Küçük | Farklı boyutlu baseline: traceback, rapor yok, çıkış kodu 1 | Düzeltildi, aynı test |
| B4 | Küçük | Yanlış yazılan senaryo adı sessizce yok sayılıyor | Düzeltildi, test: `test_unknown_scenario_name_is_rejected` (sistem) |
| B5 | Küçük | `approve`, FAIL sayfayı uyarısız baseline yapıyor | Düzeltildi (`--force` gerekir), test: `test_approve_refuses_failed_page_without_force` |
| B6 | Kozmetik | Tekrarlanan sayfa adı raporda yanlış görüntü gösteriyor | Düzeltildi, test: `test_repeated_pages_run_once` |
| B7 | Küçük | Docker imajındaki kurulu kopya proje dışından çalışınca yolları yanlış çözüyor | Düzeltildi (imajda düzenlenebilir kurulum) |
| B8 | Kozmetik | Rapor ve klasör zamanları UTC | Düzeltildi (`TZ=Europe/Istanbul`) |

Düzeltmelerin hepsi aynı adımlarla yeniden denenerek doğrulandı. Kusur yoğunluğu metriği için bu olayların
GitHub Issues'a olay şablonuyla girilmesi gerekir.

## Değerlendirme

- **Kapsanan alanlar:** komut satırı girdileri, geçersiz parçalar, sağlayıcıların yedeğe düşmesi, kararsız test,
  baseline onayı, rapor görünümü, ortam hataları.
- **Kapsanamayanlar:** gerçek Gemini ve Claude cevapları (anahtar yok), `evaluate` komutunun hata durumları, birden
  fazla kişinin aynı anda admin sayfasını kullanması.
- **Gözlem:** Bulguların çoğu "mutlu yol" dışındaki hata yönetimindeydi. Otomatik testler mutlu yolu ve tanımlı hata
  sınıflarını sınıyordu; SDK'nın beklenmeyen istisna türü (B1) ve Selenium'un ağ hatası (B2) ancak keşifsel
  denemeyle ortaya çıktı.
- **Sonraki oturum için öneri:** API anahtarlarıyla, sınır senaryolarda (`render_shift_2px`, `font_fallback`)
  modelin kararını ve gerekçesini incelemek.
