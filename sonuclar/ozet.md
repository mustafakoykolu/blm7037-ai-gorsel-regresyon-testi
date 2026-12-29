## Ana tablo (test yarısı, tohum 42)

| Yöntem | Precision | Recall | F1 | Doğruluk | F1 (10 tohum) |
| --- | --- | --- | --- | --- | --- |
| Piksel farkı | 0.552 | 1.000 | 0.711 | 0.594 | 0.600 ± 0.097 |
| SSIM | 0.593 | 1.000 | 0.744 | 0.656 | 0.718 ± 0.051 |
| CLIP | 0.750 | 0.938 | 0.833 | 0.812 | 0.842 ± 0.071 |
| DINOv2 | 0.727 | 1.000 | 0.842 | 0.812 | 0.845 ± 0.066 |
| CLIP (tam sayfa) | 0.593 | 1.000 | 0.744 | 0.656 | 0.656 ± 0.133 |
| DINOv2 (tam sayfa) | 0.667 | 0.875 | 0.757 | 0.719 | 0.792 ± 0.080 |
| Naif (piksel > 0) | 0.500 | 1.000 | 0.667 | 0.500 | 0.667 ± 0.000 |

## Görülmemiş bozulma türü (eşik diğer 15 türle seçildi, 64 örnek)

| Yöntem | Precision | Recall | F1 | AUC |
| --- | --- | --- | --- | --- |
| Piksel farkı | 0.453 | 0.750 | 0.565 | 0.606 |
| SSIM | 0.553 | 0.812 | 0.658 | 0.793 |
| CLIP | 0.757 | 0.875 | 0.812 | 0.948 |
| DINOv2 | 0.794 | 0.844 | 0.818 | 0.923 |
| CLIP (tam sayfa) | 0.561 | 0.719 | 0.630 | 0.836 |
| DINOv2 (tam sayfa) | 0.750 | 0.750 | 0.750 | 0.854 |

## Bozulma bazında yanlış sayısı (tohum 42 eşikleri, 4 sayfa üzerinden)

| Bozulma | Etiket | Piksel farkı | SSIM | CLIP | DINOv2 | CLIP (tam sayfa) | DINOv2 (tam sayfa) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| buton_yok | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| menu_yok | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| metin_tasmasi | hata | 1/4 | 0/4 | 1/4 | 1/4 | 0/4 | 4/4 |
| ust_uste_binme | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| gorsel_kirik | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| fiyat_okunmaz | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| duzen_bozuk | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| baslik_kesik | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| renk_tonu | kozmetik | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| kayma_1px | kozmetik | 4/4 | 4/4 | 0/4 | 0/4 | 4/4 | 0/4 |
| kose_yuvarlama | kozmetik | 1/4 | 2/4 | 2/4 | 4/4 | 4/4 | 4/4 |
| golge | kozmetik | 4/4 | 3/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| harf_araligi | kozmetik | 4/4 | 4/4 | 2/4 | 0/4 | 4/4 | 0/4 |
| kalin_baslik | kozmetik | 4/4 | 4/4 | 3/4 | 2/4 | 4/4 | 1/4 |
| dolgu | kozmetik | 4/4 | 4/4 | 2/4 | 1/4 | 1/4 | 1/4 |
| arka_plan_tonu | kozmetik | 4/4 | 1/4 | 0/4 | 0/4 | 4/4 | 2/4 |
