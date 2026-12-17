# Demo yedek raporu (B planı)

İnternet, API veya Docker demo sırasında çalışmazsa bu raporlar gösterilir. 2026-12-17'de Docker ortamında
(`docker-chrome-1280x1024`, Chrome 159) **kural tabanlı sağlayıcıyla** (`--provider rule_based`, internetsiz) üretildi.

| Klasör | Komut | Sonuç |
| --- | --- | --- |
| `tur1/report.html` | `run --scenarios dynamic_data,render_shift_1px,missing_button,font_fallback` | 4 sayfa FAIL, 4 olay açıldı |
| `tur2/report.html` | `run --scenarios new_theme` | Ürün detayı, ürün listesi, giriş PASS (olaylar onay testiyle kapandı); ana sayfa FAIL |
| `incidents/` | – | 2. turdan sonraki olay durumları |

Kural tabanlı mod farkın zararsız veya kasıtlı olduğunu ayırt edemez. Bu yüzden 1. turda ana sayfa ve ürün
listesi, 2. turda da ana sayfa (kasıtlı tema değişikliği) FAIL görünür. Yapay zekâ ile beklenen sonuçlar
(ana sayfa ve ürün listesi PASS, tema değişikliği WARN) bu raporla değil, Gemini veya Claude ile alınan bir
provada üretilecek raporla gösterilmelidir. Bu fark, yapay zekâ katmanının neden gerekli olduğunu anlatmak için de
kullanılabilir.
