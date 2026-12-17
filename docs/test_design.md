# Test tasarımı

ISO/IEC/IEEE 29119 akışı: **test koşulu → test durumu → test prosedürü**. Test prosedürleri pytest testleridir;
her durumun yanında onu uygulayan test yazılıdır.

## 1. Test koşulları

| Kimlik | Test koşulu |
| --- | --- |
| TK1 | Görüntü farkı eşiklere göre doğru sınıflanır (SSIM, fark oranı) |
| TK2 | Geçersiz girdi (farklı boyut) anlaşılır biçimde reddedilir |
| TK3 | Nihai karar karar tablosuna uyar |
| TK4 | Düşük güvenli YZ cevabı kendiliğinden geçmez |
| TK5 | Olay yaşam döngüsü yalnızca geçerli geçişlere izin verir |
| TK6 | Sağlayıcı hatasında kural tabanlı yedek devreye girer |
| TK7 | Her senaryo yalnızca kendi sayfasını bozar ve klasik yöntemle yakalanır |
| TK8 | Kararsız (flaky) farklar YZ'ye gitmez |

## 2. Eşdeğer parçalama ve sınır değer analizi

### SSIM eşiği (sayfa geneli 0,995)

| Parça | Değer | Beklenen | Test |
| --- | --- | --- | --- |
| Geçersiz alt sınır dışı | – | (SSIM 0–1 aralığında üretilir) | – |
| Fark var | 0,994 | fark var | `test_ssim_threshold_boundaries[0.994-True]` |
| Sınır | 0,995 | fark yok | `test_ssim_threshold_boundaries[0.995-False]` |
| Fark yok | 0,996 | fark yok | `test_ssim_threshold_boundaries[0.996-False]` |
| Sayfaya özel sıkı eşik (ürün detayı 0,997) | 0,996 | fark var | `test_page_specific_thresholds_are_stricter` |

### Fark oranı eşiği (%0,01 = 0,0001)

| Değer | Beklenen | Test |
| --- | --- | --- |
| %0,009 | fark yok | `test_diff_ratio_threshold_boundaries[9e-05-False]` |
| %0,01 | fark yok | `test_diff_ratio_threshold_boundaries[0.0001-False]` |
| %0,011 | fark var | `test_diff_ratio_threshold_boundaries[0.00011-True]` |

### YZ güveni (0,70)

| Değer | Beklenen kural | Test |
| --- | --- | --- |
| 0,69 | K6 (WARN, insan incelemesi) | `test_confidence_threshold_boundaries[0.69-K6]` |
| 0,70 | K3 (FAIL) | `test_confidence_threshold_boundaries[0.7-K3]` |
| 0,71 | K3 (FAIL) | `test_confidence_threshold_boundaries[0.71-K3]` |

### Piksel toleransı (16 / 255)

| Parça | Örnek | Beklenen | Test |
| --- | --- | --- | --- |
| Tolerans altı (yumuşatma gürültüsü) | kanal farkı ≤ 5 | değişmiş sayılmaz | `test_small_channel_change_below_tolerance_is_ignored` |
| Tolerans üstü | buton kaybolur | değişmiş, tek bölge | `test_missing_button_is_found_as_one_region` |

### Kayma senaryoları (sınır değer deneyi)

1 px ve 2 px kayma insan gözüyle fark edilmez kabul edilir (doğru cevap PASS); 20 px kayma hatadır (FAIL).
Yapay zekânın bu sınırı nerede çizdiği `evaluate` ile ölçülür.

### Geçersiz parça

| Girdi | Beklenen | Test |
| --- | --- | --- |
| Farklı boyutlu iki görüntü | `ValueError`, "boyutları farklı" mesajı | `test_different_sizes_give_clear_error` |
| Bilinmeyen sağlayıcı adı | `ValueError` | `test_get_classifier` |
| Bilinmeyen senaryo adı (uygulama tarafı) | yok sayılır | `test_parse_scenarios_ignores_unknown_names` |
| Bilinmeyen senaryo adı (komut satırı) | "Bilinmeyen senaryo" hatası | `test_unknown_scenario_name_is_rejected` |
| Tekrarlanan sayfa adı | bir kez koşar | `test_repeated_pages_run_once` |

## 3. Karar tablosu (`decide()`)

| Koşul / sonuç | K1 | K2 | K3 | K4 | K5 | K6 |
| --- | --- | --- | --- | --- | --- | --- |
| Klasik fark var mı? | Hayır | Evet | Evet | Evet | Evet | Evet |
| Fark 3/3 tekrarlandı mı? | – | Hayır | Evet | Evet | Evet | Evet |
| YZ sınıfı | – | – | gerçek hata | dinamik içerik / render gürültüsü | kasıtlı değişiklik | herhangi |
| YZ güveni ≥ 0,70 mı? | – | – | Evet | Evet | Evet | Hayır |
| **Sonuç** | PASS | WARN | FAIL + olay | PASS | WARN | WARN |
| **Test** | `test_k1_…` | `test_k2_…` | `test_k3_…` | `test_k4_…` (2 sınıf) | `test_k5_…` | `test_k6_…` |

Karar tablosu kapsaması: 6 / 6 kural (%100). YZ sınıfı `is_bug` alanından türetilir: `is_bug = true` → gerçek hata;
aksi hâlde `intentional_change` → kasıtlı, diğerleri → zararsız.

## 4. Durum geçişi testi (olay yaşam döngüsü)

```text
          FAIL                PASS (onay testi)
(yok) ─────────► Açık ──────────────────────► Kapalı
                                               │  ▲
                                   FAIL        │  │ PASS (onay testi)
                                               ▼  │
                                           Yeniden açık
```

| Başlangıç | Olay | Hedef | Geçerli mi? | Test |
| --- | --- | --- | --- | --- |
| (yok) | FAIL | Açık | Evet | `test_first_failure_opens_incident` |
| Açık | FAIL | Açık (güncellenir, kopya açılmaz) | Evet | `test_repeated_failure_updates_instead_of_duplicate` |
| Açık | PASS | Kapalı | Evet | `test_pass_closes_open_incident_as_confirmation_test` |
| Kapalı | FAIL | Yeniden açık | Evet | `test_failure_after_close_reopens` |
| Yeniden açık | PASS | Kapalı | Evet | `test_reopened_can_be_closed_again` |
| Açık | – | Yeniden açık | Hayır | `test_invalid_transitions_are_rejected` |
| Açık / Kapalı / Yeniden açık | – | aynı durum veya Açık | Hayır | `test_invalid_transitions_are_rejected` (6 durum) |

Geçerli geçişlerin tamamı sınandı (0-anahtar kapsaması).

## 5. Deneyime dayalı teknikler

### Hata tahminleme: görsel hata kataloğu

Tipik görsel hatalar düşünülerek seçilen senaryolar ve doğru cevapları (`scenarios.yaml`):

| Senaryo | Sayfa | Tahmin edilen hata türü | Doğru cevap |
| --- | --- | --- | --- |
| `missing_button` | Ürün detayı | Öğe kaybolması | FAIL, kritik |
| `overlap` | Ana sayfa | Üst üste binme | FAIL, büyük |
| `price_contrast` | Ürün listesi | Düşük kontrast | FAIL, büyük |
| `text_overflow` | Ürün listesi | Metin taşması | FAIL, küçük |
| `misalign_20px` | Ürün listesi | Hizalama bozukluğu | FAIL, küçük |
| `font_fallback` | Giriş | Yazı tipi yüklenememesi | FAIL, kozmetik |
| `dynamic_data` | Ana sayfa | Maskelenmemiş dinamik veri | PASS |
| `render_shift_1px` / `2px` | Ürün listesi | Tarayıcı / işletim sistemi güncellemesi | PASS |
| `new_theme` / `promo_text` | Ana sayfa | Kasıtlı tasarım değişikliği | WARN |

### Keşifsel test

Oturumun tüzüğü, notları ve bulunan 8 kusur `docs/exploratory_session.md` dosyasındadır; kusurların hepsi düzeltilip testle güvenceye alındı.

## 6. Test durumları özeti

| Seviye | Dosya | Test sayısı |
| --- | --- | --- |
| Bileşen | `tests/unit/` | 106 |
| Tümleştirme | `tests/integration/` | 6 |
| Sistem | `tests/system/` | 21 (4 baseline + 15 senaryo + 1 uçtan uca CLI + 1 bilinmeyen senaryo) |
