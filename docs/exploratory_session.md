# Keşifsel test oturumu

> Oturum yapıldıktan sonra doldurulur.

| Alan | Değer |
| --- | --- |
| Tüzük (charter) | VisionGuard raporunu ve karar akışını, eşik sınırlarına yakın ve beklenmeyen görsel değişikliklerle keşfet; yanlış PASS ve kafa karıştırıcı rapor çıktısı ara. |
| Süre | 60 dakika |
| Test eden | |
| Tarih | |
| Ortam | Docker Compose, `docker-chrome-1280x1024`, sağlayıcı: |

## Fikir listesi

- Birden fazla senaryoyu aynı sayfada birlikte açmak (ör. `new_theme` + `overlap`).
- Pencere boyutu farklı bir baseline ile koşmak (geçersiz parça).
- Koşu sırasında `/admin/scenarios` sayfasından senaryo değiştirmek (kararsız test beklenir).
- Ağ kesikken Gemini / Claude sağlayıcısını seçmek (yedeğe düşme).
- `approve` sonrası aynı senaryoyla yeniden koşmak (PASS beklenir).
- Raporu dar ekranda açmak, kaydırıcıyı uçlara çekmek.

## Notlar

| Zaman | Ne denendi | Gözlem | Olay / soru |
| --- | --- | --- | --- |
| | | | |

## Bulunan olaylar

| Olay (GitHub Issue) | Önem | Özet |
| --- | --- | --- |
| | | |

## Değerlendirme

Kapsanan alanlar, kapsanamayanlar ve sonraki oturum için öneriler:
