# VisionGuard – Yapay zekâ ile görsel regresyon testi

BLM7037 Yazılım Test Mühendisliği projesi. Muhammet Ali Şeker, Mustafa Emre Köykolu, Kerem Akkale.

VisionGuard, kendi yazdığımız 4 sayfalık **MiniMarket** web uygulamasının ekran görüntülerini Selenium WebDriver
ile alır ve onaylı baseline görüntülerle karşılaştırır. Klasik karşılaştırma (piksel farkı, SSIM, maskeleme) farkı
bulur; yapay zekâ görü modeli farkın **gerçek hata** mı, **zararsız gürültü** mü, yoksa **kasıtlı bir tasarım
değişikliği** mi olduğuna karar verip Türkçe açıklar.

## Mimari

```text
MiniMarket (Flask) ──► Selenium yakalama ──► Klasik karşılaştırma ──► fark yok ─────────────► PASS (K1)
                       (locator, explicit     (piksel, SSIM, kutular)   │
                        wait, maskeleme)                                 ▼
                                                              3 kez yakala: 3/3 değilse ──► WARN (K2, kararsız)
                                                                         │ 3/3
                                                                         ▼
                                                       YZ sınıflandırıcı (Gemini / Claude / kural tabanlı)
                                                                         │
                                         gerçek hata ─► FAIL + olay (K3) │ zararsız ─► PASS (K4)
                                         kasıtlı ─► WARN, onay bekler (K5) │ güven < 0,70 ─► WARN (K6)
```

| Modül | Görev |
| --- | --- |
| `demo_app/` | MiniMarket: 4 sayfa, 11 açılıp kapatılabilen senaryo, `/admin/scenarios` |
| `visionguard/capture.py` | Selenium (yerel veya `Remote`), locator'lar, explicit wait, dinamik alan maskeleme |
| `visionguard/compare.py` | Piksel farkı, SSIM, fark bölgelerini kutulama (`CompareResult`) |
| `visionguard/pipeline.py` | Sayfa akışı: yakala → karşılaştır → 3 kez tekrar → YZ → karar |
| `visionguard/decision.py` | Altı kurallı karar tablosu (`decide()`) |
| `visionguard/classifiers/` | Ortak arayüz ve `Verdict`; Gemini, Claude, kural tabanlı sınıflandırıcı |
| `visionguard/incident.py` | Olay raporları ve durum geçişleri (Açık → Kapalı → Yeniden açık) |
| `visionguard/report.py` | Önce/sonra kaydırıcılı HTML rapor |
| `visionguard/evaluate.py` | 15 durumluk doğru cevap setinde karışıklık matrisi ve metrikler |
| `visionguard/cli.py` | `baseline`, `run`, `approve`, `evaluate` komutları |

## Kurulum ve çalıştırma (Docker, önerilen)

Gerekenler: Docker Desktop (veya Docker Engine + Compose v2).

```bash
cp .env.example .env            # isteğe bağlı: API anahtarları
docker compose build
docker compose up -d app selenium
```

- Uygulama: <http://localhost:5000> · senaryolar: <http://localhost:5000/admin/scenarios>
- Tarayıcıyı canlı izlemek: <http://localhost:7900> (şifresiz noVNC)

Komutlar Docker içinde şöyle çalışır (Git Bash kullanıyorsanız başına `MSYS_NO_PATHCONV=1` ekleyin):

```bash
docker compose run --rm visionguard baseline                       # onaylı görüntüleri alır
docker compose run --rm visionguard run --scenarios overlap,new_theme
docker compose run --rm visionguard approve home                   # kabul edilen değişikliği baseline yapar
docker compose run --rm visionguard evaluate --provider all        # 15 durum, docs/metrics.md güncellenir
docker compose run --rm --entrypoint pytest visionguard            # tüm testler
```

`run` komutu `--scenarios` verilmezse sunucudaki seçimi (admin sayfası) kullanır; `--scenarios ""` tüm senaryoları
kapatır; bilinmeyen senaryo adı hata verir. `--provider` ile sağlayıcı seçilir, `--pages detail,login` ile sayfa
sınırlanır. Çıkış kodu: FAIL varsa 1; ortam sorunu (uygulamaya ulaşılamadı, sayfa zamanında hazır olmadı) veya
yapılandırma hatası (ör. farklı boyutlu baseline) varsa 2.

`approve`, son koşuda FAIL (gerçek hata) olan bir sayfayı yalnızca `--force` ile onaylar.

Rapor `reports/run-<zaman>/report.html`, olaylar `reports/incidents/` altına yazılır.

> Not: Uygulama konteyner ağında `http://minimarket:5000` adresiyle açılır. `app` adı, HSTS ön yüklemeli `.app`
> üst alan adıyla çakıştığı için Chrome bu adresi HTTPS'e zorluyor.

## Docker'sız yerel çalıştırma

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
flask --app demo_app.app run                          # ayrı bir terminalde
python -m visionguard baseline
python -m visionguard run --headed --scenarios missing_button
pytest -m "not system"                                # hızlı koşu (tarayıcı gerektirmez)
```

Yerelde Chrome'u Selenium Manager indirir. Yerel baseline'lar `baselines/local-chrome-1280x1024/` klasörüne yazılır
ve git'e girmez; onaylı baseline'lar yalnızca Docker ortamında üretilir (`baselines/docker-chrome-1280x1024/`).

## Yapay zekâ kısmı

Sağlayıcı `.env` içindeki `AI_PROVIDER` ile seçilir (`gemini`, `claude`, `rule_based`) veya `--provider` ile verilir.
Üçü de aynı arayüzü ve aynı JSON şemasını (`VerdictSchema`) kullanır:

```json
{
  "category": "missing_element",
  "is_bug": true,
  "severity": "critical",
  "confidence": 0.93,
  "affected_area": "Ürün detayı, sağ sütun",
  "explanation_tr": "Sepete ekle butonu görünmüyor; kullanıcı satın alma yapamaz.",
  "suggested_title": "Ürün detayında Sepete ekle butonu kayboldu"
}
```

- Modele baseline, güncel ve kutulu fark görüntüsü ile sayfanın kısa açıklaması gönderilir. Yalnızca 3/3 tekrarlanan
  farklar modele gider.
- **Gemini** (`google-genai`): `GEMINI_API_KEY`; model `GEMINI_MODEL` (varsayılan `gemini-flash-latest`). Ücretsiz
  katmanda maliyet 0 yazılır. Ücretsiz katmana gönderilen veriler Google tarafından kullanılabilir; modele yalnızca
  demo uygulamasının ekranları gönderilir.
- **Claude** (`anthropic`): `ANTHROPIC_API_KEY`; model `CLAUDE_MODEL` (varsayılan `claude-opus-5-5`, daha ucuz:
  `claude-sonnet-5-5`, `claude-haiku-5-5`). Cevap `client.messages.parse()` ve Pydantic şemasıyla zorunlu tutulur.
  Opus ve Sonnet için sunucu taraflı yedek model (`fallbacks: "default"`) açıktır: güvenlik sınıflandırıcısı bir
  isteği reddederse API isteği uygun bir modelde yeniden koşar. Maliyet her çağrı için token sayısından hesaplanır.
- **Kural tabanlı:** API anahtarı yoksa, istek hata verirse, kota dolarsa veya model yanıtı reddederse otomatik
  devreye girer; raporda kararı hangi sağlayıcının verdiği ve neden yedeğe düşüldüğü yazar. İnternetsiz çalışır.
- Düşük güvenli cevap (güven < 0,70) hiçbir zaman kendiliğinden geçmez: WARN olur ve insan onayı ister.

## Testler ve kalite

| Seviye | Konum | İçerik |
| --- | --- | --- |
| Bileşen | `tests/unit/` | EP/BVA, karar tablosu, durum geçişi, sahte API ile sınıflandırıcılar, Flask duman testleri |
| Tümleştirme | `tests/integration/` | Sahte yakalama + karşılaştırma + sahte YZ + karar + olay + rapor |
| Sistem | `tests/system/` (`-m system`) | Gerçek Chrome: onaylı baseline regresyonu, 15 durum, uçtan uca CLI |

Statik analiz: `ruff check .`, `ruff format --check .` (McCabe C901 ≤ 10), `radon cc/mi/raw`. Ölçülen değerler
`docs/metrics.md` dosyasındadır. CI (`.github/workflows/ci.yml`) aynı Docker Compose dosyasıyla lint, testler,
kapsama eşiği ve görsel regresyon koşusunu çalıştırır; SonarQube Cloud işi `SONAR_ENABLED` değişkeni ve
`SONAR_TOKEN` secret'ı tanımlanınca açılır (`sonar-project.properties` içindeki anahtarlar doldurulmalı).

## Belgeler

- `docs/test_plan.md` – IEEE 829 test planı, risk tablosu, izlenebilirlik
- `docs/test_design.md` – EP, BVA, karar tablosu, durum geçişi, hata tahminleme
- `docs/review_log.md` – resmi gözden geçirme kaydı (şablon)
- `docs/exploratory_session.md` – keşifsel test oturumu ve bulunan kusurlar
- `docs/metrics.md` – kapsama, McCabe, MI, LOC, YZ metrikleri
- `docs/test_summary_report.md` – çıkış kriterlerinin değerlendirmesi

## Canlı demo (özet)

1. `/admin/scenarios` sayfasında `dynamic_data`, `render_shift_1px`, `missing_button`, `font_fallback` açılır.
2. `docker compose run --rm visionguard run` → raporda klasik karar dört sayfada FAIL; YZ ile ana sayfa ve ürün
   listesi PASS, diğer ikisi FAIL ve olay raporu açılır.
3. Senaryolar kapatılıp `new_theme` açılır, `run` tekrarlanır → ana sayfa WARN (kasıtlı), `approve home`;
   ürün detayı ve giriş PASS olduğu için olaylar onay testiyle "Kapalı" olur.
4. B planı: `--provider rule_based` (internetsiz). Kural tabanlı modla üretilmiş yedek rapor
   `reports/demo_backup/` altındadır (bkz. oradaki README).
