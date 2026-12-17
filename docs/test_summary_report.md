# Test özet raporu – VisionGuard

> M4 aşamasında doldurulur. Aşağıdaki "ölçülen" değerler 2026-12-17 tarihli geliştirme koşularından alınmıştır;
> yapay zekâ sağlayıcılarıyla yapılacak ölçüm ve süreç adımları tamamlandıkça güncellenir.

| Alan | Değer |
| --- | --- |
| Rapor kimliği | VG-TSR-001 |
| İlgili plan | VG-TP-001 (`docs/test_plan.md`) |
| Test edilen sürüm | |
| Ortam | Docker Compose, `selenium/standalone-chrome:4.55.0-20261212` (Chrome 159), 1280×1024 |

## 1. Özet

Hipotez (YZ katmanı recall = 1,0 korurken yanlış alarm oranını belirgin biçimde düşürür):
_Gemini ve Claude ölçümünden sonra doldurulacak._

## 2. Çıkış kriterlerinin değerlendirmesi

| Kriter | Hedef | Ölçülen | Durum |
| --- | --- | --- | --- |
| 15 durumun tamamı koşuldu | 15 / 15 | 15 / 15 (klasik ve kural tabanlı) | Sağlandı |
| YZ hattında recall | 1,0 | Kural tabanlı: 1,00. Gemini / Claude: _ölçülecek_ | Bekliyor |
| YZ hattında yanlış alarm oranı | ≤ %10 | Kural tabanlı: %56 (klasikle aynı). Gemini / Claude: _ölçülecek_ | Bekliyor |
| Açık kritik veya büyük olay | 0 | Keşifsel oturumdaki 2 büyük olay düzeltildi; GitHub Issues kontrol edilecek | Bekliyor |
| İfade kapsaması | ≥ %80 | %92,9 | Sağlandı |
| Dal kapsaması | ≥ %70 | %83,6 | Sağlandı |
| Her fonksiyonda v(G) | ≤ 10 | en yüksek 8 | Sağlandı |

## 3. Sapmalar ve gerekçeleri

| Sapma | Gerekçe |
| --- | --- |
| Yorum oranı %30 hedefinin çok altında (radon: %2) | Kod yazım kuralı yorumları yalnızca koddan anlaşılmayan noktalarla sınırlar; fonksiyonlar kısa ve adları açıklayıcı. |
| Uygulama konteynere `http://app:5000` yerine `http://minimarket:5000` ile açılır | `.app` HSTS ön yüklemeli bir üst alan adı olduğundan Chrome bu adresi HTTPS'e zorluyor; servis adı `app` kaldı, ağ takma adı eklendi. |
| Keşifsel test oturumu 60 dakika yerine yaklaşık 15 dakika sürdü ve bir yapay zekâ asistanı tarafından yürütüldü | Tüzükteki fikirlerin hepsi denendi; ekip bulguları gözden geçirmeli, gerekirse ikinci bir oturum yapmalı. |

## 4. Test faaliyetlerinin özeti

| Faaliyet | Sonuç |
| --- | --- |
| Bileşen testleri (`tests/unit`) | 106 test, tümü geçti |
| Tümleştirme testleri (`tests/integration`) | 6 test, tümü geçti |
| Sistem testleri (`tests/system`, gerçek Chrome) | 21 test, tümü geçti |
| Statik analiz (Ruff, C901 ≤ 10) | İhlal yok |
| Resmi gözden geçirme (test planı) | `docs/review_log.md`: _doldurulacak_ |
| Keşifsel test oturumu | 2026-12-17, yaklaşık 15 dk, 8 kusur bulundu ve düzeltildi (`docs/exploratory_session.md`) |
| Demo yedek raporu (çevrimdışı, kural tabanlı) | Üretildi: `reports/demo_backup/` |
| Demo provaları (biri çevrimdışı) | _ekip tarafından yapılacak_ |

## 5. Olaylar

| Ölçüt | Değer |
| --- | --- |
| Keşifsel oturumda bulunan / düzeltilen | 8 / 8 (2 büyük, 4 küçük, 2 kozmetik) |
| Açılan / kapanan olay (GitHub Issues) | |
| Önem dağılımı (kritik / büyük / küçük / kozmetik) | |
| Kusur yoğunluğu (kusur / KLOC) | `docs/metrics.md` |

## 6. Değerlendirme ve öneriler

_Ürün kalitesi, kalan riskler ve bir sonraki sürüm için öneriler._

## 7. Onaylar

| Rol | Ad | Tarih |
| --- | --- | --- |
| Test süreci sahibi | | |
| Ekip üyesi | | |
| Ekip üyesi | | |
