# Yapay Zekâ ile Görsel Regresyon Test – Uygulama Planı

Dec 13, 2026 · @mali

## Özet ve kapsam

**VisionGuard**, kendi yazdığımız 4 sayfalık MiniMarket web uygulamasının ekran görüntülerini Selenium WebDriver ile alıp onaylı baseline görüntülerle karşılaştıran bir görsel regresyon test aracıdır. Klasik karşılaştırma (piksel farkı, SSIM, maskeleme) farkı bulur. Yapay zekâ görü modeli ise farkın gerçek hata mı, zararsız gürültü mü, yoksa kasıtlı bir tasarım değişikliği mi olduğuna karar verip Türkçe açıklar.

**Çözülen problem.** Piksel bazlı karşılaştırma; yazı tipi yumuşatma (anti-aliasing), 1–2 px kaymalar ve saat, sayaç gibi dinamik veriler yüzünden çok sayıda yanlış alarm (false positive) üretir. Ders notlarındaki çözüm olan maskeleme yalnızca önceden bilinen alanlarda işe yarar ve kasıtlı tasarım değişikliğini hatadan ayıramaz.

**Hipotez.** Yapay zekâ katmanı, hiçbir gerçek hatayı kaçırmadan (recall = 1,0) yanlış alarm oranını belirgin biçimde düşürür. Bu, doğru cevabı (ground truth) önceden bilinen 15 senaryoluk bir sette klasik yöntemle karşılaştırılarak ölçülür.

**Kapsamda olanlar**

- MiniMarket demo uygulaması (Flask + HTML/CSS/JS): 4 sayfa, açılıp kapatılabilen 11 senaryo.
- Selenium WebDriver + pytest ile otomatik ekran görüntüsü: locator'lar, explicit wait, dinamik alan maskeleme.
- Klasik karşılaştırma motoru: piksel farkı, SSIM, fark bölgelerini kutulama (OpenCV).
- Yapay zekâ katmanı: tek arayüz arkasında Gemini, Claude ve API gerektirmeyen kural tabanlı sınıflandırıcı.
- Karar tablosuyla PASS / WARN / FAIL kararı ve insan onaylı baseline güncelleme (`approve`).
- Çıktılar: önce/sonra kaydırıcılı HTML rapor, otomatik olay raporu, metrik raporu, GitHub Actions CI.
- Test süreci belgeleri: IEEE 829 test planı, test tasarımı, gözden geçirme kaydı, test özet raporu.

**Kapsam dışı:** sunum (ekip hazırlayacak), React gibi bir SPA çatısı, Selenium Grid ile çoklu tarayıcı ızgarası, mobil cihaz testi, kendi modelimizi eğitmek.

## Mimari

Sistem dört bileşenden oluşur: uygulama, Selenium yakalama, klasik karşılaştırma ve yapay zekâ sınıflandırıcı. Yalnızca üç denemede de tekrarlanan farklar yapay zekâya gider; bu hem maliyeti hem kararsız (flaky) sonuçları düşürür.

*Diagram: Yapay zekâ, klasik yöntemin yanlış alarmlarını eler (VisionGuard akışı · 4 bileşen, 1 karar, 4 sonuç)*

Her sayfa için klasik yöntemin tek başına vereceği karar ve nihai karar yan yana rapora yazılır; karşılaştırma metrikleri bu iki sütundan hesaplanır. Bileşenler düz Python fonksiyonlarıyla konuşur. Ortak veri yapıları `CompareResult` (SSIM, fark oranı, bölgeler, görüntü yolları) ve `Verdict` (yapay zekâ çıktısı) dataclass'larıdır.

## Teknoloji yığını

Dil olarak Python seçildi. Ders notlarındaki Selenium örnekleri Java ile yazılmış, ama WebDriver API'si Python'da aynı kavramlarla çalışır: `By.ID`, `WebDriverWait`, `expected_conditions`. Görüntü işleme ve yapay zekâ kütüphaneleri Python'da en sade hâliyle kullanılabiliyor, bu da üç kişinin kodu okumasını kolaylaştırır.

| Katman | Araç | Ders notundaki karşılığı |
| --- | --- | --- |
| Demo uygulama | Flask + Jinja2 şablonları, sade HTML/CSS/JS | 07: web mimarisinin temelleri (HTML, CSS, JavaScript) |
| Tarayıcı otomasyonu | Selenium WebDriver 4, Chrome (headless); Docker’da resmi Selenium Chrome imajına `Remote` sürücüyle bağlanır, yerelde sürücüyü Selenium Manager indirir | 07: WebDriver, locator'lar, bekleme türleri |
| Çalışma ortamı | Docker + Docker Compose: tek `Dockerfile` (uygulama ve VisionGuard), sabit sürüm etiketli `selenium/standalone-chrome` imajı | 05: test planında test ortamı; 02: ortam değişikliğinden kaynaklanan regresyon |
| Test kuluçkası | pytest, pytest-html, `--junitxml` ile test günlüğü | 06: test kuluçkası / birim test çerçevesi (JUnit'in karşılığı) |
| Test karşılaştırıcı | Pillow, scikit-image (SSIM), OpenCV | 06: karşılaştırma araçları, beklenen ve gerçek sonuçların maskelenmesi |
| Yapay zekâ | Gemini API (`google-genai`), Claude API (`anthropic`), API'siz kural tabanlı yedek | 06: araç kullanmanın riskleri (aşırı güven), bu yüzden insan onayı |
| Raporlama | Jinja2 HTML rapor, önce/sonra kaydırıcısı (yaklaşık 30 satır saf JS), Markdown olay raporu | 05: olay raporu ve test özet raporu |
| Statik analiz | Ruff (lint, format, McCabe kuralı C901 en fazla 10), radon, SonarQube Cloud | 03: statik analiz ve kodlama standartları; 08: McCabe, Halstead, MI, SonarQube |
| Kapsama | pytest-cov (ifade ve dal kapsaması) | 04: ifade ve karar kapsaması; 06: kapsam ölçme araçları |
| Konfigürasyon ve CI | Git, GitHub, GitHub Actions (aynı Docker Compose dosyasıyla), sürüm etiketleri | 02: sürekli tümleştirme; 06: konfigürasyon yönetimi araçları |
| Olay ve gözden geçirme | GitHub Issues (olay raporu şablonu), PR incelemesi ve kontrol listesi | 03: gözden geçirme ve kontrol listeleri; 06: olay yönetimi araçları |

**Yapay zekâ sağlayıcısı ve maliyet.** Sağlayıcı `.env` dosyasındaki `AI_PROVIDER` değişkeniyle seçilir (`gemini`, `claude` veya `rule_based`). Üçü de aynı arayüzü ve aynı JSON çıktısını kullanır; demoda değerlendirme setinde en iyi sonucu veren sağlayıcı kullanılır.

- **Gemini:** ücretsiz katmanda Flash ve Flash-Lite modelleri ücretsizdir. Ücretsiz katman verileri Google ürünlerini geliştirmek için kullanılabildiğinden modele yalnızca demo uygulamasının ekran görüntüleri gönderilir. Geliştirme sırasında varsayılan sağlayıcı budur.
- **Claude:** yeni API hesaplarına artık ücretsiz kredi verilmiyor; en az 5 dolarlık kredi alınması gerekiyor. Varsayılan model `claude-opus-5-5`; daha ucuz seçenekler `claude-sonnet-5-5` ve `claude-haiku-5-5` (üç kimlik de geçerli API model adıdır). Tahmini maliyet, üç ekran görüntüsü (yaklaşık 5 bin girdi token'ı) için Opus 5.5 ile çağrı başına 3 sent civarı, Haiku 5.5 ile 0,1 sentin altındadır.
- **Kural tabanlı:** API anahtarı yoksa, istek hata verirse veya model yanıtı reddederse otomatik devreye girer; böylece demo internetsiz de çalışır.

Anahtarlar `.env` dosyasında (repoya girmez) ve CI'da GitHub Secrets içinde tutulur.

## Yapay zekâ kısmı nasıl çalışır

Yapay zekâ, klasik karşılaştırmanın söyleyemediği şeyi söyler: farkın ne anlama geldiğini. Klasik motor "bir şey değişti" der; görü modeli bunun gerçek hata mı, zararsız gürültü mü, yoksa kasıtlı bir değişiklik mi olduğunu sınıflandırır ve gerekçesini yazar.

**Aşama 1 – Klasik tespit (her zaman çalışır, ücretsiz)**

1. Selenium sabit pencere boyutunda (1280×1024) sayfayı açar, animasyonları kapatır ve sayfanın hazır işaretini explicit wait ile bekler. Sayfalara menüdeki bağlantılar tıklanarak gidilir; giriş sayfası hatalı bilgiyle doldurulup hata mesajı göründükten sonra yakalanır.
2. Bilinen dinamik alanlar (footer'daki saat) CSS seçicisiyle bulunur, `element.rect` ile koordinatı alınır ve gri kutuyla maskelenir.
3. Piksel fark oranı ve SSIM skoru hesaplanır; fark haritası eşiklenir ve değişen bölgeler OpenCV ile kutulanır.
4. SSIM ≥ 0,995 ve fark oranı ≤ %0,01 ise sonuç PASS'tir ve yapay zekâ çağrılmaz.
5. Fark varsa sayfa iki kez daha yakalanır. Fark üç denemenin üçünde de görülmezse test kararsız (flaky) sayılır; bu, ders notlarındaki "semptomu üç kez tekrar üret" önerisinin karşılığıdır.

**Aşama 2 – Yapay zekâ ile sınıflandırma**

Modele baseline, güncel ve kutulu fark görüntüsü ile sayfanın kısa açıklaması gönderilir. Cevap şemayla zorunlu tutulur (Claude'da `client.messages.parse()` ve bir Pydantic modeli, Gemini'de JSON şeması); böylece serbest metin ayrıştırmaya gerek kalmaz.

```json
{
  "category": "layout_shift | overlap | color_contrast | missing_element | text_overflow | dynamic_content | rendering_noise | intentional_change",
  "is_bug": true,
  "severity": "critical | major | minor | cosmetic",
  "confidence": 0.93,
  "affected_area": "Ürün detayı, sağ sütun",
  "explanation_tr": "Sepete ekle butonu görünmüyor; kullanıcı satın alma yapamaz.",
  "suggested_title": "Ürün detayında Sepete ekle butonu kayboldu"
}
```

Önem dereceleri statik test dersindeki ölçekle aynıdır: kritik, büyük (major), küçük (minor), kozmetik. Prompt kabul edilebilir değişikliği ve hatayı örneklerle tanımlar; düşük güvenli bir cevap hiçbir zaman kendiliğinden geçmez.

**Karar tablosu.** Nihai karar `decide()` fonksiyonunda tek bir karar tablosuyla verilir (dinamik test dersi: karar tabloları). Altı kuralın her biri bir birim testiyle sınanır, yani karar tablosu kapsaması %100'dür.

| Koşul / sonuç | K1 | K2 | K3 | K4 | K5 | K6 |
| --- | --- | --- | --- | --- | --- | --- |
| Klasik fark var mı? | Hayır | Evet | Evet | Evet | Evet | Evet |
| Fark 3/3 tekrarlandı mı? | – | Hayır | Evet | Evet | Evet | Evet |
| YZ sınıfı | – | – | gerçek hata | dinamik içerik veya render gürültüsü | kasıtlı değişiklik | herhangi |
| YZ güveni ≥ 0,70 mı? | – | – | Evet | Evet | Evet | Hayır |
| **Sonuç** | PASS | WARN (kararsız test) | FAIL + olay raporu | PASS (yanlış alarm elendi) | WARN (onay bekler) | WARN (insan incelemesi) |

**Yedek ve hata durumları.** API anahtarı yoksa, istek zaman aşımına uğrarsa, kota dolarsa veya model yanıtı reddederse sınıflandırıcı kural tabanlı moda düşer; raporda kararı hangi sağlayıcının verdiği yazar. Kural tabanlı mod aynı JSON'u basit eşiklerle üretir: sayfanın %30'undan fazlası değiştiyse `layout_shift`, tek ve küçük bir bölgede yalnızca renk değiştiyse `color_contrast` gibi. Bu modun zararsız farkları ayırmada ne kadar zayıf kaldığı ölçümde görünür.

**Ölçüm: yapay zekâ gerçekten fark yaratıyor mu?**

On beş senaryonun doğru cevabı `scenarios.yaml` dosyasında tutulur (bir sonraki bölümdeki tablo). `evaluate` komutu her senaryoyu klasik yöntemle ve her sağlayıcıyla koşar; pozitif sınıf "gerçek hata"dır. Her yöntem için bir karışıklık matrisi (TP, FP, TN, FN) ve şu metrikler üretilir:

- Doğruluk (accuracy), kesinlik (precision), duyarlılık (recall) ve yanlış alarm oranı (FPR).
- Beklenen kararla (PASS, WARN, FAIL) birebir eşleşme oranı.
- Çağrı başına gecikme (ms) ve koşu başına maliyet; bunlar işlevsel olmayan (performans) ölçümlerdir.

## Demo uygulaması ve test senaryoları

MiniMarket, veritabanı olmadan (ürünler bir JSON dosyasında) çalışan küçük bir Flask mağazasıdır. Gerçekçi görünecek kadar zengin, ama bir kişinin rahatlıkla bitirebileceği kadar sadedir.

| Sayfa | URL | İçerik |
| --- | --- | --- |
| Ana sayfa | `/` | Üst menü, kampanya banner'ı, öne çıkan 3 ürün, canlı sipariş sayacı, footer'da saat |
| Ürün listesi | `/products` | 8 ürünlük grid, kategori filtresi, fiyatlar |
| Ürün detayı | `/products/<id>` | Görsel, açıklama, fiyat, "Sepete ekle" butonu |
| Giriş | `/login` | E-posta ve şifre formu, hata mesajı alanı |

Senaryolar iki yolla açılır: URL parametresi (`?scenarios=overlap,new_theme`) veya `/admin/scenarios` sayfasındaki onay kutuları. Seçim sunucuda tutulur, böylece sunumda tarayıcıdan açılan bir senaryo Selenium'un açtığı oturumda da görünür. Her senaryo `<body>` etiketine yalnızca bir CSS sınıfı ekler, kod sade kalır.

**Senaryo kataloğu ve doğru cevaplar.** Gerçek hatalar ders notlarındaki hata tahminleme tekniğiyle, yani tipik görsel hatalar düşünülerek seçildi. Doğru cevapları yapay zekâ kodunu yazmayan kişi belirler (bağımsız test). Son iki sütun beklentidir; gerçek sonuçlar `metrics.md`'ye yazılır.

| Senaryo | Sayfa | Ne olur | Doğru cevap | Klasik beklenti | YZ beklentisi |
| --- | --- | --- | --- | --- | --- |
| `missing_button` | Ürün detayı | "Sepete ekle" kaybolur | FAIL, kritik | FAIL | FAIL |
| `overlap` | Ana sayfa | Banner menünün üzerine biner | FAIL, büyük | FAIL | FAIL |
| `price_contrast` | Ürün listesi | Fiyat beyaz zeminde açık griye döner | FAIL, büyük | FAIL | FAIL |
| `text_overflow` | Ürün listesi | Uzun ürün adı kartın dışına taşar | FAIL, küçük | FAIL | FAIL |
| `misalign_20px` | Ürün listesi | Bir kart 20 px kayar | FAIL, küçük | FAIL | FAIL |
| `font_fallback` | Giriş | Yazı tipi yüklenemez, varsayılan serif'e düşer | FAIL, kozmetik | FAIL | FAIL |
| `dynamic_data` | Ana sayfa | Sipariş sayacı ve "son güncelleme" metni değişir (maskelenmemiş) | PASS | FAIL (yanlış alarm) | PASS |
| `render_shift_1px` | Ürün listesi | İçerik 1 px kayar (tarayıcı veya işletim sistemi güncellemesi gibi) | PASS | FAIL (yanlış alarm) | PASS |
| `render_shift_2px` | Ürün listesi | İçerik 2 px kayar | PASS | FAIL (yanlış alarm) | PASS |
| `new_theme` | Ana sayfa | Butonlar tutarlı biçimde maviden yeşile geçer | WARN (kasıtlı) | FAIL (yanlış alarm) | WARN |
| `promo_text` | Ana sayfa | Banner metni "Kış indirimi" olur | WARN (kasıtlı) | FAIL (yanlış alarm) | WARN |
| Temiz (4 durum) | 4 sayfa | Hiçbir senaryo açık değil | PASS | PASS | PASS |

Toplam 15 durum vardır: 6 gerçek hata (pozitif), 9 hatasız durum (negatif). Kayma senaryoları aynı zamanda bir sınır değer deneyidir: 1 ve 2 px insan gözüyle fark edilmez kabul edilir, 20 px hatadır; yapay zekânın bu sınırı nerede çizdiği ölçülür.

## Repo yapısı

Tek repo, üç ana klasör: uygulama, test aracı, belgeler. Her dosyanın bir sahibi vardır (iş bölümüne bakın).

```text
visionguard/
├── demo_app/                    # Kişi A
│   ├── app.py                   # Flask rotaları + seçili senaryolar
│   ├── scenarios.py             # senaryo adı → CSS sınıfı
│   ├── products.json
│   ├── templates/               # base, index, products, detail, login, admin
│   └── static/                  # style.css, scenarios.css, live.js
├── visionguard/                 # Kişi B ve C
│   ├── config.py                # eşikler, sayfalar, maske seçicileri, SELENIUM_URL
│   ├── capture.py               # B: Selenium (yerel veya Remote), locator'lar, explicit wait, maske
│   ├── compare.py               # B: piksel farkı, SSIM, bölge kutulama
│   ├── decision.py              # B: karar tablosu (decide)
│   ├── classifiers/             # C: base, gemini, claude, rule_based
│   ├── incident.py              # C: olay raporu + durum geçişleri
│   ├── evaluate.py              # C: karışıklık matrisi ve metrikler
│   ├── report.py                # C: HTML rapor + kaydırıcılı şablon
│   └── cli.py                   # baseline, run, approve, evaluate
├── scenarios.yaml               # veri güdümlü test: senaryo, sayfa, doğru cevap
├── tests/
│   ├── unit/                    # bileşen testleri
│   ├── integration/             # yakalama + karşılaştırma + sahte YZ
│   └── system/                  # çalışan uygulamaya karşı görsel regresyon
├── baselines/docker-chrome-1280x1024/  # onaylı görüntüler, konfigürasyon başına klasör
├── reports/                     # üretilen raporlar ve olaylar (.gitignore)
├── docs/
│   ├── test_plan.md             # IEEE 829: kapsam, yaklaşım, ortam, riskler, kriterler
│   ├── test_design.md           # EP, BVA, karar tablosu, durum geçişi, keşifsel test
│   ├── review_log.md            # test planının resmi gözden geçirme kaydı
│   ├── metrics.md               # kapsama, McCabe, MI, kusur yoğunluğu, YZ metrikleri
│   └── test_summary_report.md   # çıkış kriterlerinin değerlendirmesi
├── .github/
│   ├── workflows/ci.yml         # docker compose ile aynı ortamda koşar
│   ├── pull_request_template.md # gözden geçirme kontrol listesi
│   └── ISSUE_TEMPLATE/incident.md
├── Dockerfile                   # Python imajı: uygulama ve VisionGuard ortak
├── docker-compose.yml           # app, selenium, visionguard servisleri
├── .dockerignore
├── .env.example                 # AI_PROVIDER, GEMINI_API_KEY, ANTHROPIC_API_KEY
├── pyproject.toml               # bağımlılıklar, Ruff ve pytest ayarları
├── sonar-project.properties
└── README.md
```

**Docker ortamı.** `docker-compose.yml` üç servis tanımlar: `app` (MiniMarket), `selenium` (sabit sürüm etiketli resmi Chrome imajı, `shm_size: 2g`, izleme için 7900 portu) ve `visionguard` (CLI). `app` ve `visionguard` aynı `Dockerfile`’dan üretilir. `SELENIUM_URL` tanımlıysa `capture.py` uzak tarayıcıya bağlanır ve uygulamayı `http://app:5000` adresinden açar; tanımlı değilse yerel Chrome kullanılır. Böylece Chrome sürümü ve yazı tipleri üç kişinin bilgisayarında ve CI’da aynıdır.

Onaylı baseline'lar yalnızca bu Docker ortamında üretilir ve git'te tutulur. Referans mimari CI'daki amd64’tür; Apple Silicon Mac’te ARM imajı birkaç piksel farklı çizerse o kişi kendi yerel baseline klasörünü kullanır. Docker’sız yerel çalıştırma da desteklenir, ama onun baseline’ı ayrı klasöre yazılır. Hangi baseline'ın hangi ortama ait olduğu klasör adından anlaşılır (konfigürasyon yönetimi).

Komut satırı kullanımı:

- `docker compose up -d app selenium` – uygulamayı ve tarayıcıyı başlatır; tarayıcı `http://localhost:7900` adresinden izlenebilir.
- `docker compose run --rm visionguard <komut>` – aşağıdaki komutların hepsini Docker içinde çalıştırır.
- `python -m visionguard baseline` – onaylı görüntüleri alır.
- `python -m visionguard run --scenarios overlap,new_theme` – karşılaştırır, karar verir, rapor ve olayları üretir.
- `python -m visionguard approve home` – kabul edilen değişikliği yeni baseline yapar.
- `python -m visionguard evaluate --provider all` – 15 durumu koşar, `metrics.md` tablolarını üretir.
- `pytest` – birim, tümleştirme ve sistem testleri; `pytest -m "not system"` hızlı koşudur.

## Ders kavramlarıyla eşleme

Ders notlarındaki her konu projede somut bir dosya, test veya çıktıyla karşılanıyor ve terimler notlardaki adlarıyla kullanılıyor. Sunumda bu tablo doğrudan bir slayt olabilir.

| Ders | Notlardaki kavram | Projedeki karşılığı |
| --- | --- | --- |
| 01 Temeller | Yanlışlık (error) → kusur (defect) → başarısızlık (failure) | CSS'te yapılan yanlışlık `scenarios.css`'te bir kusur olur; sayfada görünen bozukluk başarısızlıktır |
| 01 Temeller | Yedi test prensibi | PASS "kusur yok" demek değildir; olaylar sayfa başına sayılır (kusur kümelenmesi); senaryo seti her aşamada yenilenir (bağışıklık paradoksu) |
| 01 Temeller | Temel test süreci | Kilometre taşları bu beş adımı izler: planlama ve kontrol, analiz ve tasarım, geliştirme ve çalıştırma, çıkış kriterlerini değerlendirme ve raporlama, test kapatma |
| 02 Yaşam döngüsü | Test seviyeleri | Bileşen: `tests/unit`; tümleştirme: `tests/integration`; sistem: `tests/system`; kabul: değerlendirme setinin çıkış kriterleriyle yorumlanması |
| 02 Yaşam döngüsü | Onay testi ve gerileme (regresyon) testi | Her değişiklikte tüm sayfalar yeniden koşar; düzeltilen hatayı doğrulayan koşu onay testidir ve olayı kapatır |
| 02 Yaşam döngüsü | Ortam değişikliğinde regresyon, bakım testi, sürekli tümleştirme | `render_shift` senaryoları tarayıcı veya işletim sistemi güncellemesini taklit eder; CI her PR'da koşar |
| 03 Statik test | Resmi olmayan gözden geçirme, kontrol listeleri | Her PR başka bir ekip üyesince PR şablonundaki kontrol listesiyle incelenir |
| 03 Statik test | Resmi gözden geçirme aşamaları ve rolleri (moderatör, yazar, katip) | Test planı bir kez resmi gözden geçirmeden geçer; bulgular önem derecesiyle `review_log.md`'ye yazılır |
| 03 Statik test | Statik analiz, kodlama standartları, çevrimsel karmaşıklık, veri akışı | Ruff kodlama standardını ve McCabe kuralını (C901, en fazla 10) uygular; kullanılmayan değişken uyarısı (F841) bir veri akışı anomalisidir |
| 04 Dinamik test | ISO/IEC/IEEE 29119: test koşulu → test durumu → test prosedürü, izlenebilirlik | `test_design.md` koşulları ve durumları listeler; pytest testleri prosedürdür; gereksinim → test izlenebilirlik tablosu test planındadır |
| 04 Dinamik test | Eşdeğer parçalama, sınır değer analizi | SSIM eşiği için 0,994 / 0,995 / 0,996; fark oranı için %0,009 / %0,01 / %0,011; YZ güveni için 0,69 / 0,70 / 0,71. Geçersiz parça: farklı boyutlu iki görüntü anlaşılır bir hata mesajı verir |
| 04 Dinamik test | Karar tabloları | `decide()` fonksiyonunun 6 kurallı karar tablosu, kural başına bir test |
| 04 Dinamik test | Durum geçişi testi | Olay yaşam döngüsü: Açık → Kapalı (onay testi geçti) → Yeniden açık; geçerli ve geçersiz geçiş testleri, geçerli geçişlerin tamamı (0-anahtar kapsaması) |
| 04 Dinamik test | İfade ve karar kapsaması, hata tahminleme, keşifsel test | pytest-cov ile ifade ve dal kapsaması; hata kataloğu hata tahminlemeyle seçildi; 60 dakikalık bir keşifsel test oturumu notu |
| 05 Organizasyon | Test planı, test yaklaşımı, giriş ve çıkış kriterleri | IEEE 829 başlıklarıyla `test_plan.md` (özeti aşağıda) |
| 05 Organizasyon | Risk = olasılık × etki, ürün ve proje riskleri, risk temelli test | 1–5 ölçekli risk tablosu; en riskli sayfa ilk sırada ve en sıkı eşikle test edilir |
| 05 Organizasyon | Olay yönetimi: olay raporu, yaşam döngüsü, semptomu üç kez tekrar üretme | Her FAIL için otomatik olay raporu (özet, adımlar, beklenen ve gerçekleşen, önem, öncelik, ekran görüntüleri, 3/3 tekrar); aynı sayfadaki yeni FAIL kopya olay açmaz, mevcut olayı günceller |
| 05 Organizasyon | Test izleme, konfigürasyon yönetimi, test özet raporu, sürüm raporu | Kusur yoğunluğu ve başarısızlık oranı izlenir; baseline'lar konfigürasyon klasörlerinde sürümlenir; her etiket için GitHub Release notu; sonda `test_summary_report.md` |
| 06 Test araçları | Test yürütme aracı, test kuluçkası, karşılaştırıcı ve maskeleme, kapsam ölçme aracı | Selenium ve pytest yürütür; `compare.py` karşılaştırır ve maskeler; pytest-cov kapsamı ölçer |
| 06 Test araçları | Betikleme seviyeleri: veri güdümlü betikleme | Senaryolar ve doğru cevaplar `scenarios.yaml`'dadır; tek bir parametrik test hepsini okuyup koşar |
| 06 Test araçları | Araç riskleri (aşırı güven), pilot proje, prob etkisi | Düşük güvenli YZ kararı WARN olur ve insan onayı ister; proje bir YZ test aracının pilot değerlendirmesi olarak sunulur; headless tarayıcının render'ı değiştirme riskine karşı baseline ve test aynı ayarlarla alınır |
| 07 Test otomasyonu | WebDriver ve locator'lar (id, name, linkText, CSS, XPath) | `By.ID` sayfa hazır işareti, `By.NAME` giriş formu, `By.LINK_TEXT` menü gezinmesi, `By.CSS_SELECTOR` maskelenecek alanlar; XPath tek bir örnekte, kırılganlığı yorumda açıklanarak |
| 07 Test otomasyonu | ImplicitWait, ExplicitWait, FluentWait, Thread.sleep | `WebDriverWait` + `expected_conditions` (explicit); `poll_frequency` ve `ignored_exceptions` ile FluentWait davranışı; `time.sleep` yok |
| 07 Test otomasyonu | Selenium istisnaları; video kalitesini ölçme örneği | `TimeoutException` ürün kusuru değil, ortam sorunu olarak raporlanır; SSIM, görüntü ve video kalitesi ölçümünde kullanılan algısal bir benzerlik metriğidir |
| 08 Kalite metrikleri | ISO 25010, LOC (SLOC, LLOC, yorum oranı), McCabe v(G), Halstead, bakım yapılabilirlik indeksi | Görsel hatalar ISO 25010'daki kullanılabilirliği etkiler. Kod metrikleri radon ile ölçülür; hedefler: fonksiyon başına v(G) ≤ 10, tüm dosyalarda MI sınıfı A, yorum oranı %30'a yakın |
| 08 Kalite metrikleri | CK metrikleri (DIT, NOC), SonarQube | Sınıflandırıcı hiyerarşisinde DIT = 1, NOC = 3 (McCabe önerisi NOC ≤ 3); SonarQube Cloud kod kokularını ve tekrarlanan kodu raporlar |
| 08 Kalite metrikleri | Kusur yoğunluğu (kusur / KLOC) | Geliştirme sırasında kendi kodumuzda bulunan kusurlar GitHub Issues'ta sayılır ve KLOC'a bölünür |

### Test planı özeti (`docs/test_plan.md`)

- **Test öğeleri:** MiniMarket'in 4 sayfası (sistem testi) ve VisionGuard'ın kendi kodu (bileşen ve tümleştirme testleri).
- **Test edilmeyecekler:** ödeme akışının işlevselliği, yük altında performans, Chrome dışındaki tarayıcılar (kabul edilen risk).
- **Test ortamı:** Docker Compose ile sabit sürüm etiketli Selenium Chrome imajı, 1280×1024 pencere, animasyonlar kapalı; ortam sürümleri test raporuna yazılır.
- **Yaklaşım:** risk temelli, otomatik regresyon ve veri güdümlü; her değişiklikte tüm sayfalar koşar.
- **Giriş kriterleri:** uygulama ayakta, baseline'lar iki kişi tarafından onaylı, birim testleri yeşil, lint temiz, test planı gözden geçirmeden geçmiş.
- **Çıkış kriterleri:** 15 durumun tamamı koşuldu; YZ hattında recall = 1,0 ve yanlış alarm oranı ≤ %10; açık kritik veya büyük olay yok; ifade kapsaması ≥ %80, dal kapsaması ≥ %70; tüm fonksiyonlarda v(G) ≤ 10.
- **Askıya alma kriteri:** aynı sayfanın iki ardışık temiz yakalaması farklıysa (kararsız ortam) koşu durdurulur ve önce ortam düzeltilir.

Risk tablosu (olasılık ve etki 1–5 ölçeğinde, öncelik = olasılık × etki):

| Risk | Tür | Olasılık | Etki | Öncelik | Önlem |
| --- | --- | --- | --- | --- | --- |
| Ürün detayında "Sepete ekle" görünmez olur | Ürün | 3 | 5 | 15 | Sayfa ilk sırada ve en sıkı eşikle test edilir |
| API kotası veya internet demo sırasında kesilir | Proje | 3 | 4 | 12 | Kural tabanlı yedek mod ve önceden üretilmiş yedek rapor |
| YZ gerçek bir hatayı zararsız sayıyor (yanlış negatif) | Ürün | 2 | 5 | 10 | Güven 0,70'in altındaysa WARN; recall bir çıkış kriteridir |
| Headless tarayıcı farklı render ediyor (prob etkisi) | Proje | 3 | 3 | 9 | Baseline ve test aynı ortamda, aynı ayarlarla alınır |
| Bir ekip üyesinin işi gecikiyor | Proje | 3 | 3 | 9 | Ortak veri yapıları M1'de sabitlenir, herkes sahte veriyle paralel ilerler |
| Dinamik içerik yanlış alarm üretiyor | Ürün | 4 | 2 | 8 | Bilinen alanlar maskelenir, kalanını YZ ayırır |

## Kilometre taşları

Proje beş aşamada biter ve aşamalar ders notlarındaki temel test sürecini izler. Her aşamanın sonunda `main` dalı çalışır durumdadır ve bir sürüm etiketi atılır; M1–M3 arasında üç kişi paralel çalışır.

1. **M0 – Planlama ve kontrol (`v0.1`)**: repo iskeleti, `pyproject.toml`, Ruff ayarı, `Dockerfile` ve `docker-compose.yml`, CI'da lint, PR ve olay şablonları. Test planı taslağı ve risk tablosu yazılır, ardından resmi gözden geçirmeden geçer.
   - Bitti kriteri: `review_log.md` gözden geçirmenin çıkış kriterini sağlar (sayfa başına en fazla 3 kritik veya büyük bulgu).
2. **M1 – Analiz ve tasarım (`v0.2`)**: MiniMarket'in 4 sayfası ve dinamik öğeleri, `capture.py` ve `baseline` komutu, `test_design.md`'de test koşulları ve durumları. `CompareResult` ve `Verdict` veri yapıları ortaklaşa sabitlenir.
   - Bitti kriteri: Docker’da iki ardışık yakalama maskeyle birebir aynıdır (kararlılık), aynı yakalama üç kişinin bilgisayarında aynı sonucu verir ve 4 baseline onaylanır.
3. **M2 – Geliştirme: klasik motor ve senaryolar (`v0.3`)**: `compare.py`, 11 senaryo, `scenarios.yaml`, karar tablosu, üç kez tekrar üretme ve `run` komutu; EP ve BVA birim testleri.
   - Bitti kriteri: klasik yöntem 6 gerçek hatanın tamamını yakalar, temiz sayfalar PASS olur.
4. **M3 – Geliştirme ve çalıştırma: yapay zekâ ve raporlama (`v0.4`)**: kural tabanlı, Gemini ve Claude sınıflandırıcıları; önce/sonra kaydırıcılı HTML rapor; olay raporu ve durum geçişleri; `approve` komutu.
   - Bitti kriteri: API anahtarı olmadan da rapor üretilir; zararsız ve kasıtlı senaryolar YZ ile beklenen karara ulaşır.
5. **M4 – Çıkış kriterlerini değerlendirme, raporlama ve kapatma (`v1.0`)**: `evaluate` ile karışıklık matrisleri ve `metrics.md`; kapsama, radon ve SonarQube Cloud; keşifsel test oturumu; `test_summary_report.md`; README ve sürüm notu; en az iki demo provası (biri internetsiz).
   - Bitti kriteri: test planındaki çıkış kriterlerinin tamamı sağlanır ya da sapmalar özet raporda gerekçelendirilir.

## İş bölümü ve git geçmişi

Her kişi bir katmanın sahibidir, ama herkes kod, test ve belge yazar; böylece git geçmişi dengeli olur ve sunumda herkes kendi parçasını anlatır. Hedef kişi başı 25–30 anlamlı commit ve 5–6 PR'dır.

|  | Kişi A – Uygulama ve test süreci | Kişi B – Otomasyon ve klasik motor | Kişi C – Yapay zekâ ve ölçüm |
| --- | --- | --- | --- |
| Kod | `demo_app/` tümü: 4 sayfa, dinamik öğeler, 11 senaryo, `/admin/scenarios` | `capture.py`, `compare.py`, `decision.py`, `config.py`, `cli.py` (baseline, run) | `classifiers/`, `incident.py`, `report.py` ve kaydırıcı, `evaluate.py`, `cli.py` (approve, evaluate) |
| Test | Flask duman (smoke) testleri, senaryoların doğru CSS sınıfını eklediğini doğrulayan testler | `compare` için EP ve BVA, karar tablosu testleri, `tests/system` | Sınıflandırıcı testleri (sahte API), olay durum geçişi testleri, metrik hesaplama testleri |
| Belge | `test_plan.md` ve risk tablosu, `review_log.md` (moderatör), `scenarios.yaml` doğru cevapları, keşifsel test notu, `test_summary_report.md` | `test_design.md` (EP, BVA, karar tablosu, durum geçişi), README mimari bölümü | `metrics.md`, README yapay zekâ bölümü |
| Altyapı | M0 iskeleti, PR ve olay şablonları | `ci.yml`, `Dockerfile` ve `docker-compose.yml`, SonarQube Cloud bağlantısı | `.env.example`, API anahtarı yönetimi |
| Demoda anlattığı | Uygulama, senaryolar, test planı ve riskler | Selenium akışı, SSIM ve fark görüntüsü, karar tablosu | Yapay zekâ kararı, rapor, olay raporu, metrikler |

Doğru cevapları (`scenarios.yaml`) yapay zekâ kodunu yazmayan A belirler; bu, ders notlarındaki bağımsız test fikrinin küçük bir uygulamasıdır.

**Dallar (branch) ve sıra**

| Aşama | Kişi A | Kişi B | Kişi C |
| --- | --- | --- | --- |
| M0 | `chore/project-skeleton`, `chore/pr-and-incident-templates`, `docs/test-plan-draft` | `ci/lint-workflow` | `docs/readme-and-env`, `feat/verdict-schema` |
| M1 | `feat/demo-app-pages`, `feat/dynamic-widgets`, `docs/review-log` | `feat/selenium-capture`, `feat/masking`, `feat/baseline-command` | `feat/report-template` (sahte veriyle), `feat/rule-based-classifier` |
| M2 | `feat/scenario-toggles`, `feat/admin-scenarios-page`, `data/scenarios-ground-truth` | `feat/pixel-ssim-compare`, `feat/decision-table`, `test/compare-boundaries` | `feat/incident-report`, `test/incident-states` |
| M3 | `test/demo-app-smoke`, `docs/risk-update` | `feat/reproduce-3x`, `test/system-visual-suite` | `feat/gemini-classifier`, `feat/claude-classifier`, `feat/before-after-slider`, `feat/approve-command` |
| M4 | `docs/exploratory-session`, `docs/test-summary-report`, README son hâli | `ci/full-pipeline`, `ci/sonarcloud`, `test/coverage-gaps` | `feat/evaluate-command`, `docs/metrics` |

C'nin raporu ve sınıflandırıcıları B'nin `CompareResult` çıktısına bağlıdır. Bu yüzden M1'in ilk gününde ikisi veri yapılarını birlikte sabitler; C sahte veriyle beklemeden ilerler.

**Git kuralları**

- `main` korumalıdır, doğrudan push yoktur. Her iş bir dal ve PR ile gelir; PR'ı başka bir ekip üyesi onaylar. İnceleme döngüsü: A, B'nin; B, C'nin; C, A'nın PR'larını inceler.
- Birleştirme yöntemi "Create a merge commit" veya "Rebase and merge" olur; squash tüm commit'leri teke indirdiği için kişisel geçmişi siler.
- Herkes kendi bilgisayarında `git config user.name` ve `user.email` değerlerini kendi GitHub hesabıyla eşler; aksi hâlde commit'ler profile bağlanmaz.
- Commit mesajları her zaman tamamen Türkçe olur, İngilizce kelime veya önek karışmaz. Basit ve kısa bir cümleyle ne yapıldığını anlatır: `SSIM karşılaştırması eklendi`, `Fark oranı için sınır değer testleri yazıldı`, `Test planına çıkış kriterleri eklendi`. Küçük ve sık commit, tek dev commit'ten iyidir.
- **Kesin kural:** Commit’lerde ve PR’larda Claude veya başka bir yapay zekâ asla ortak yazar (co-author) olarak yazılmaz. `Co-Authored-By: Claude` satırı, oturum bağlantısı veya “Generated with Claude Code” notu eklenmez. Ortak yazar satırı yalnızca birlikte çalışan ekip üyeleri için kullanılır.
- Her aşama sonunda `v0.x` etiketi atılır. Geliştirmede bulunan kusurlar GitHub Issues'a olay şablonuyla açılır ve `Fixes #12` içeren bir PR ile kapanır; bu kayıtlar kusur yoğunluğu metriğinin verisidir.

**Kod yazım kuralları**

- Kod basit ve kolay anlaşılır olur; yalnızca isteneni yapar. Gereksiz soyutlama, sınıf veya ileride lazım olur diye eklenen özellik yoktur.
- Yorumlar az, kısa ve sadedir. Sadece kodun kendisinden anlaşılmayan noktaları açıklar.
- Fonksiyonlar kısa tutulur (McCabe v(G) ≤ 10 kuralı bunu zaten zorunlu kılar).

## Canlı demo senaryosu

Demo yaklaşık 10 dakikalık, iki turlu ve üç kişiye bölünmüş bir akıştır. Öncesinde Docker Desktop açık, imajlar indirilmiş, `docker compose up -d app selenium` çalışmış ve tarayıcı izleme sayfası (`localhost:7900`) bir sekmede açıktır.

**1. tur: yanlış alarm ve gerçek hata**

1. **(A, 1 dk)** MiniMarket'i göster ve `/admin/scenarios` sayfasında dört senaryoyu aç: `dynamic_data` (ana sayfa), `render_shift_1px` (ürün listesi), `missing_button` (ürün detayı), `font_fallback` (giriş). Hikâye: "Bir geliştirici CSS'i değiştirdi, ana sayfaya da canlı sayaç eklendi."
2. **(B, 2 dk)** `docker compose run --rm visionguard run` komutunu çalıştır; izleme sekmesinde Selenium’un dört sayfayı tek tek açtığı görünür. Terminalde sayfa başına SSIM, fark oranı ve "3/3 tekrarlandı" satırları akar.
3. **(C, 2 dk)** HTML raporu aç. "Klasik karar" sütununda dört sayfanın hepsi FAIL'dir. "Nihai karar" sütununda ana sayfa ve ürün listesi yapay zekâ açıklamasıyla PASS, diğer ikisi FAIL'dir. Kaydırıcıyla `missing_button` sayfasını önce/sonra karşılaştır ve otomatik olay raporunu aç.

**2. tur: düzeltme, kasıtlı değişiklik ve onay testi**

4. **(A, 1 dk)** "Geliştirici düzeltti": dört senaryoyu kapat, tasarım ekibinin kasıtlı değişikliği olan `new_theme`'i aç ve `run` komutunu tekrar çalıştır.
5. **(C, 1 dk)** Ana sayfa WARN olur; yapay zekâ bunu kasıtlı tema değişikliği olarak açıklar. `approve home` ile yeni tasarım baseline olur. Ürün detayı ve giriş PASS olduğu için iki olay onay testiyle "Kapalı" durumuna geçer.
6. **(B, 1 dk)** GitHub'da önceden hazırlanmış hatalı bir PR'ın CI'da kırmızıya düştüğünü göster (görsel test, lint, kapsama).
7. **(C, 2 dk)** `metrics.md`: klasik yöntem ve yapay zekâ için karışıklık matrisleri, yanlış alarm oranı ve recall. Kapanış cümlesi: hipotez tuttu mu?

**B planı (internet, API veya Docker sorunu):** `--provider rule_based` bayrağı verilir veya anahtar kaldırılır; araç kural tabanlı sınıflandırıcıya geçer ve rapor yine üretilir. Docker çalışmazsa aynı komutlar `venv` ile yerelde çalıştırılır (`python -m visionguard run --headed`). Ayrıca provada üretilen rapor `reports/demo_backup/` altında ve bir ekran kaydı hazır tutulur.

## Konuyu tam karşılama kontrol listesi

Teslimden önce her madde, repodaki kanıtıyla (dosya, rapor veya CI çıktısı) birlikte işaretlenir.

- [ ] **Görsel test:** Karşılaştırma ekran görüntüsü üzerinden yapılır (piksel farkı, SSIM ve fark kutuları), DOM veya metin karşılaştırması değildir.
- [ ] **Regresyon ve onay testi:** Her değişiklikte tüm sayfalar baseline'a karşı yeniden test edilir; düzeltilen hata, onay testiyle kapatılır.
- [ ] **Yapay zekâ:** Üç sonuç sınıfı (gerçek hata, zararsız fark, kasıtlı değişiklik), önem derecesi ve Türkçe açıklama üretilir; anahtar yoksa kural tabanlı yedek devreye girer.
- [ ] **Ölçülmüş fayda:** 15 vakalık doğruluk verisinde klasik yöntem ve her sağlayıcı için karışıklık matrisi, accuracy, precision, recall, yanlış alarm oranı, süre ve maliyet raporlanır.
- [ ] **Selenium:** En az dört konumlandırıcı türü (id, name, linkText, CSS) ve açık bekleme kullanılır, `sleep` yoktur, Selenium istisnaları ele alınır.
- [ ] **Test tasarımı:** Eşdeğer parçalama ve sınır değer analizi (eşikler), karar tablosu (`decide()`), durum geçişi (olay yaşam döngüsü) ve deneyime dayalı teknikler belgelenir.
- [ ] **Süreç belgeleri:** IEEE 829 test planı, risk tablosu, gözden geçirme kaydı, olay raporları ve test özet raporu repodadır.
- [ ] **Statik test:** Ruff, SonarQube Cloud ve PR gözden geçirme kontrol listesi çalışır; her PR en az bir onayla birleşir.
- [ ] **Metrikler:** Deyim kapsaması ≥ %80, karar kapsaması ≥ %70, her fonksiyonda v(G) ≤ 10; MI, LOC, yorum oranı ve hata yoğunluğu (hata/KLOC) `metrics.md` dosyasındadır.
- [ ] **Demo:** Biri çevrimdışı (`rule_based`) olmak üzere iki kez prova edilmiştir; yedek rapor ve ekran kaydı hazırdır.
- [ ] **Repo:** Temiz bir makinede README adımlarıyla kurulup çalışır; git geçmişi üç kişiye dengeli dağılmıştır.

### Açık sorular

1. **Şablon:** Hoca test planı için IEEE 829'u mu, onun yerini alan ISO/IEC/IEEE 29119-3'ü mü bekliyor? Plan IEEE 829 başlıklarını kullanıyor; gerekirse başlıklar 29119-3'e eşlenir.
2. **Yapay zekâ anahtarı:** Gemini'nin ücretsiz katmanı geliştirme için yeterli; ancak ücretsiz katmanda gönderilen veriler Google ürünlerini geliştirmek için kullanılabilir (demo uygulamasının ekranları gizli olmadığı için sorun değil). Claude için en az 5 $ kredi gerekiyor. Öneri: geliştirmede Gemini, ölçümde ve demoda iki sağlayıcı birlikte.
3. **Repo görünürlüğü:** Herkese açık mı, gizli mi? SonarQube Cloud ücretsiz planı ikisini de destekliyor (gizli projede 50 bin satıra ve 5 üyeye kadar).
4. **Dil:** Ders notlarındaki Selenium örnekleri Java ile yazılmış, plan Python kullanıyor. WebDriver komutları iki dilde aynı olduğu için kavramsal karşılık birebir korunuyor. Hoca Java şart koşarsa yakalama katmanı Java'ya çevrilebilir, ama görüntü işleme ve yapay zekâ kısmı Java'da daha uzun kod gerektirir.

## Kaynaklar

- BLM7037 Yazılım Test Mühendisliği ders notları, 2026 (bölüm 01–08).
- Gemini API fiyatlandırma ve ücretsiz katman: https://ai.google.dev/gemini-api/docs/pricing
- Claude API'de ücretsiz kredinin kaldırılması (7 Aralık 2026 kaydı): https://www.usagepricing.com/blueprint/activity/anthropic-2026-12-07-api-free-credits-removed
- SonarQube Cloud abonelik planları: https://docs.sonarsource.com/sonarqube-cloud/administering-sonarcloud/managing-subscription/subscription-plans
- Claude model kimlikleri ve fiyatları, Anthropic model tablosu (3 Kasım 2026 itibarıyla): `claude-opus-5-5` 4 $ / 20 $, `claude-sonnet-5-5` 2 $ / 10 $, `claude-haiku-5-5` 0,10 $ / 0,50 $ (milyon girdi / çıktı token başına).
- Selenium resmi Docker imajları (çoklu mimari desteği, 7900 portundan izleme, `--shm-size 2g`): https://github.com/SeleniumHQ/docker-selenium
