# Proje kuralları

- Commit ve PR'lara asla Co-Authored-By: Claude, Claude-Session ya da "Generated with Claude Code" ekleme.
- Commit mesajları tamamen Türkçe, kısa ve basit cümleler. İngilizce kelime veya feat: gibi önek yok.
- Her commit yalnızca tek bir kişinin dosyalarına dokunur (Kişi 1: magaza/, veri/etiketler.csv, docs/; Kişi 2: arac/ayarlar.py, yakala.py, yontemler.py, modelleri_indir.py, arac/Dockerfile, veri/goruntuler/; Kişi 3: arac/degerlendir.py, raporla.py, sonuc_sayfasi.py, templates/, sonuclar/).
- Kod basit ve okunur, yalnızca isteneni yapar. Gereksiz sınıf ve soyutlama yok.
- Yorumlar az, kısa, Türkçe. Dosya başında tek satırlık açıklama.
- Arayüz değişikliklerinde unslop skill'ini kullan. Mağaza CSS'i veri toplandıktan sonra değişmez.
- Görsel kontrol için webapp-testing skill'ini kullan; proje kodu Selenium kullanır.
- Sonuçlar hipoteze uydurulmaz.
