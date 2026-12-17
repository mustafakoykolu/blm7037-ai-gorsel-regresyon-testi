# Metrikler

Bu dosyadaki değerler araçlarla ölçülür; elle sayı yazılmaz. "Yapay zekâ metrikleri" bölümü
`python -m visionguard evaluate` komutu tarafından otomatik güncellenir.

## Kapsama (pytest-cov)

Komut: `docker compose run --rm --entrypoint pytest visionguard --cov --cov-report=term --cov-report=xml`
(birim + tümleştirme + sistem testleri, 133 test).

| Ölçüt | Değer | Hedef (çıkış kriteri) | Durum |
| --- | --- | --- | --- |
| İfade (statement) kapsaması | %92,9 (783 / 843) | ≥ %80 | Sağlandı |
| Dal (karar) kapsaması | %83,6 (112 / 134) | ≥ %70 | Sağlandı |
| Karar tablosu kapsaması (`decide()`) | 6 / 6 kural | %100 | Sağlandı |
| Olay durum geçişleri (0-anahtar) | 3 / 3 geçerli geçiş + 6 geçersiz geçiş testi | %100 | Sağlandı |

Ölçüm tarihi: 2026-12-17 (keşifsel test düzeltmelerinden sonra). Kapsanmayan satırların çoğu yalnızca gerçek API'de oluşan hata dallarıdır
(`claude.py`, `gemini.py`) ve uzun süren `evaluate` döngüsüdür (`evaluate.py`).

## Kod metrikleri (radon, Ruff)

Komutlar: `radon cc visionguard demo_app -s -a`, `radon mi visionguard demo_app -s`, `radon raw visionguard demo_app -s`.

| Ölçüt | Değer | Hedef | Durum |
| --- | --- | --- | --- |
| En yüksek McCabe v(G) | 8 (`cmd_run`) | ≤ 10 | Sağlandı |
| Ortalama McCabe v(G) | 2,5 (A sınıfı, 119 blok) | – | – |
| Ruff C901 (en fazla 10) | 0 ihlal | 0 | Sağlandı |
| Bakım yapılabilirlik indeksi (MI) | Tüm dosyalar A sınıfı (en düşük: `evaluate.py` 33,0) | Tümü A | Sağlandı |
| LOC / SLOC / LLOC | 1553 / 1172 / 997 (yalnızca `visionguard` ve `demo_app`) | – | – |
| Yorum oranı (radon: C % L / (C + M) % L) | %1 / %2 (tek satırlık docstring'ler sayılmaz) | %30'a yakın | Sapma |

**Sapma gerekçesi (yorum oranı):** Projenin kod yazım kuralı "yorumlar az, kısa ve sadedir; yalnızca koddan
anlaşılmayanı açıklar" der. Fonksiyonlar kısa ve adları açıklayıcı olduğundan yorum oranı bilerek düşük tutuldu;
bu sapma test özet raporunda gerekçelendirilir.

## CK metrikleri

| Ölçüt | Değer | Not |
| --- | --- | --- |
| Sınıflandırıcı hiyerarşisi DIT | 1 | `Classifier` → `GeminiClassifier`, `ClaudeClassifier`, `RuleBasedClassifier` |
| NOC (`Classifier`) | 3 | McCabe önerisi NOC ≤ 3 |

## Kusur yoğunluğu

Geliştirme sırasında kendi kodumuzda bulunan kusurlar GitHub Issues'a olay şablonuyla açılır.

| Ölçüt | Değer |
| --- | --- |
| Keşifsel test oturumunda bulunan kusur (`docs/exploratory_session.md`) | 8 (2 büyük, 4 küçük, 2 kozmetik), hepsi düzeltildi |
| Kayıtlı kusur sayısı (GitHub Issues, `olay` etiketi) | _doldurulacak_ (yukarıdaki 8 kusur henüz girilmedi) |
| KLOC (SLOC / 1000) | 1,172 |
| Kusur yoğunluğu (kusur / KLOC) | 8 / 1,172 ≈ 6,8 (yalnızca keşifsel oturum; Issues girilince güncellenir) |

## Yapay zekâ metrikleri

Pozitif sınıf "gerçek hata"dır: doğru cevap FAIL iken tahmin FAIL ise TP. Klasik yöntem her farkı FAIL sayar.
Gemini ve Claude satırları, API anahtarlarıyla `python -m visionguard evaluate --provider all` koşulduğunda eklenir.

<!-- EVAL:START -->
Son koşu: 2026-12-17 06:37 · Ortam: docker-chrome-1280x1024

### Karışıklık matrisi ve metrikler

| Yöntem | TP | FP | TN | FN | Doğruluk | Kesinlik | Duyarlılık | Yanlış alarm oranı | Beklenen kararla eşleşme | YZ çağrısı | Yedeğe düşme | Ort. gecikme (ms) | Toplam maliyet ($) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Klasik (piksel + SSIM) | 6 | 5 | 4 | 0 | 0.67 | 0.55 | 1.00 | 0.56 | 0.67 | 0 | 0 | 0 | 0.0000 |
| YZ: rule_based | 6 | 5 | 4 | 0 | 0.67 | 0.55 | 1.00 | 0.56 | 0.67 | 11 | 0 | 19 | 0.0000 |

### Durum bazında kararlar (✗: doğru cevaptan farklı)

| Durum | Doğru cevap | Klasik (piksel + SSIM) | YZ: rule_based |
| --- | --- | --- | --- |
| `missing_button` | FAIL | FAIL | FAIL |
| `overlap` | FAIL | FAIL | FAIL |
| `price_contrast` | FAIL | FAIL | FAIL |
| `text_overflow` | FAIL | FAIL | FAIL |
| `misalign_20px` | FAIL | FAIL | FAIL |
| `font_fallback` | FAIL | FAIL | FAIL |
| `dynamic_data` | PASS | FAIL ✗ | FAIL ✗ |
| `render_shift_1px` | PASS | FAIL ✗ | FAIL ✗ |
| `render_shift_2px` | PASS | FAIL ✗ | FAIL ✗ |
| `new_theme` | WARN | FAIL ✗ | FAIL ✗ |
| `promo_text` | WARN | FAIL ✗ | FAIL ✗ |
| `clean_home` | PASS | PASS | PASS |
| `clean_products` | PASS | PASS | PASS |
| `clean_detail` | PASS | PASS | PASS |
| `clean_login` | PASS | PASS | PASS |

<!-- EVAL:END -->
