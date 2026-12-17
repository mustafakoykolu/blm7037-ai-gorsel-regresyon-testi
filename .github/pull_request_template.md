## Ne değişti?

<!-- Kısa açıklama. İlgili olay: Fixes #... -->

## Gözden geçirme kontrol listesi

Yazar işaretler, inceleyen doğrular.

- [ ] Kod yalnızca isteneni yapıyor; gereksiz soyutlama veya kullanılmayan kod yok.
- [ ] `ruff check .` ve `ruff format --check .` temiz; yeni fonksiyonlarda v(G) ≤ 10.
- [ ] Yeni veya değişen davranış için test var; `pytest` yeşil.
- [ ] Kapsama düşmedi (ifade ≥ %80, dal ≥ %70).
- [ ] Görsel değişiklik varsa baseline yalnızca Docker ortamında ve `approve` ile güncellendi; iki kişi onayladı.
- [ ] Eşik veya karar tablosu değiştiyse `docs/test_design.md` güncellendi.
- [ ] API anahtarı, `.env` veya kişisel veri commit'e girmedi.
- [ ] Commit mesajları Türkçe ve kısa; yapay zekâ ortak yazar olarak eklenmedi.

## İnceleme notları

<!-- İnceleyen: bulgular ve önem derecesi (kritik / büyük / küçük / kozmetik) -->
