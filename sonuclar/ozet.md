## Ana tablo (test yarısı, tohum 42)

| Yöntem | Precision | Recall | F1 | Doğruluk | F1 (10 tohum) |
| --- | --- | --- | --- | --- | --- |
| Piksel farkı | 0.433 | 0.929 | 0.591 | 0.438 | 0.565 ± 0.109 |
| SSIM | 0.500 | 0.929 | 0.650 | 0.562 | 0.638 ± 0.076 |
| CLIP | 0.700 | 1.000 | 0.824 | 0.812 | 0.782 ± 0.026 |
| DINOv2 | 0.737 | 1.000 | 0.848 | 0.844 | 0.789 ± 0.026 |
| CLIP (tam sayfa) | 0.522 | 0.857 | 0.649 | 0.594 | 0.631 ± 0.090 |
| DINOv2 (tam sayfa) | 0.750 | 0.857 | 0.800 | 0.812 | 0.717 ± 0.050 |
| Naif (piksel > 0) | 0.438 | 1.000 | 0.609 | 0.438 | 0.609 ± 0.000 |

## Görülmemiş bozulma türü (eşik diğer 15 türle seçildi, 64 örnek)

| Yöntem | Precision | Recall | F1 | AUC |
| --- | --- | --- | --- | --- |
| Piksel farkı | 0.450 | 0.964 | 0.614 | 0.514 |
| SSIM | 0.468 | 0.786 | 0.587 | 0.688 |
| CLIP | 0.675 | 0.964 | 0.794 | 0.861 |
| DINOv2 | 0.686 | 0.857 | 0.762 | 0.846 |
| CLIP (tam sayfa) | 0.500 | 0.821 | 0.622 | 0.741 |
| DINOv2 (tam sayfa) | 0.647 | 0.786 | 0.710 | 0.759 |

## Bozulma bazında yanlış sayısı (tohum 42 eşikleri, 4 sayfa üzerinden)

| Bozulma | Etiket | Piksel farkı | SSIM | CLIP | DINOv2 | CLIP (tam sayfa) | DINOv2 (tam sayfa) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| buton_yok | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| menu_yok | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| metin_tasmasi | hata | 1/4 | 1/4 | 0/4 | 1/4 | 1/4 | 4/4 |
| ust_uste_binme | hata | 0/4 | 0/4 | 0/4 | 0/4 | 1/4 | 0/4 |
| gorsel_kirik | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| fiyat_okunmaz | hata | 0/4 | 0/4 | 0/4 | 0/4 | 2/4 | 0/4 |
| duzen_bozuk | kozmetik | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| baslik_kesik | hata | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| renk_tonu | kozmetik | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| kayma_1px | kozmetik | 4/4 | 4/4 | 0/4 | 0/4 | 3/4 | 0/4 |
| kose_yuvarlama | kozmetik | 1/4 | 1/4 | 2/4 | 4/4 | 3/4 | 4/4 |
| golge | kozmetik | 4/4 | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| harf_araligi | kozmetik | 4/4 | 4/4 | 2/4 | 0/4 | 3/4 | 0/4 |
| kalin_baslik | kozmetik | 4/4 | 4/4 | 3/4 | 2/4 | 4/4 | 1/4 |
| dolgu | kozmetik | 4/4 | 4/4 | 2/4 | 1/4 | 0/4 | 1/4 |
| arka_plan_tonu | kozmetik | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 2/4 |
