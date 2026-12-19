# Yapay Zekâ ile Görsel Regresyon Testi

BLM7037 dersi, konu 03. Proje bir ürün değil, bir **deney**dir: dört görüntü karşılaştırma yönteminin gerçek arayüz hatalarını kozmetik farklardan ne kadar iyi ayırdığı 64 etiketli örnek üzerinde ölçülür.

- **Araştırma sorusu:** Piksel farkı, SSIM, CLIP (ViT-B/32) ve DINOv2 (small), anlamlı arayüz hatalarını kozmetik farklılıklardan ne kadar doğru ayırır?
- **Hipotez:** Piksel farkı (baseline) kozmetik değişikliklerde çok yanlış alarm verir. Embedding yöntemleri (CLIP, DINOv2) aynı recall'da daha yüksek precision ve F1 sağlar.

Ayrıntılı plan: [docs/PLAN.md](docs/PLAN.md). Etiket kuralları: [docs/etiket_kurallari.md](docs/etiket_kurallari.md).

## Nasıl çalışır

1. **Mağaza** (`magaza/`): 4 sayfalık "Köşe Kitapçı". `?bozulma=<ad>` parametresi sayfayı 16 bozulmadan biriyle çizer (8 hata, 8 kozmetik).
2. **Yakalama** (`arac/yakala.py`): Selenium her sayfanın temiz ve 16 bozuk hâlini 1280 × 1000 olarak çeker. Önce gürültü kontrolü yapılır: aynı sayfanın 3 çekimi piksel piksel aynı olmalıdır.
3. **Değerlendirme** (`arac/degerlendir.py`): her temiz–bozuk çifti için 6 skor (4 yöntem ve CLIP/DINOv2'nin tam sayfa hâli) hesaplanır. Eşik 32 kalibrasyon örneğinde seçilir, P/R/F1 diğer 32 test örneğinde ölçülür; bölme 10 tohumla tekrarlanır.
4. **Sonuç sayfası** (`arac/sonuc_sayfasi.py`, `http://localhost:8000`): seçilen bozulmayı canlı karşılaştırır ve toplu sonuçları gösterir.

`veri/goruntuler/` (68 PNG) ve `sonuclar/` repoda tutulur; veriyi yeniden toplamadan sonuç sayfası açılabilir ve rapordaki her sayı doğrulanabilir.

## Kurulum

Gerekenler: Docker Desktop (Compose v2). İmaj kurulurken `download.pytorch.org` (CPU torch) ve `huggingface.co` (model ağırlıkları) adreslerine erişim gerekir. İmaj bir kez kurulduktan sonra internet ve API anahtarı gerekmez; modeller imajın içindedir (`HF_HUB_OFFLINE=1`).

```bash
docker compose up -d --build
```

Üç servis kalkar:

| Servis | Adres | Görevi |
| --- | --- | --- |
| `magaza` | http://localhost:5000 | Demo mağaza |
| `selenium` | http://localhost:4444, izleme: http://localhost:7900 (şifresiz) | Chrome 159 (`selenium/standalone-chrome:4.55.0-20261212`) |
| `arac` | http://localhost:8000 | Yakalama, değerlendirme, sonuç sayfası |

## Komutlar

| Amaç | Komut |
| --- | --- |
| Her şeyi başlat | `docker compose up -d --build` |
| Veriyi yeniden topla | `docker compose exec arac python -m arac.yakala` |
| Sonuçları yeniden hesapla | `docker compose exec arac python -m arac.degerlendir` |
| Testleri çalıştır | `docker compose exec arac pytest` |
| Durdur | `docker compose down` |

`arac.yakala` önce gürültü kontrolünü çalıştırır ve sonucu `sonuclar/gurultu.json` dosyasına yazar; fark 0'dan büyükse veri toplamadan durur. `arac.degerlendir` yaklaşık bir dakika sürer ve `sonuclar/` içindeki tüm dosyaları yeniden yazar.

### Docker'sız yerel çalıştırma

Python 3.12 gerekir. Selenium Manager yerel Chrome'u kendisi bulur ya da indirir.

```bash
python -m venv .venv && source .venv/Scripts/activate   # Linux/macOS: .venv/bin/activate
pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-arac.txt
python -m arac.modelleri_indir
flask --app magaza/app run                               # ayrı bir terminalde açık kalır
python -m arac.yakala
python -m arac.degerlendir
python -m arac.sonuc_sayfasi                             # http://localhost:8000
pytest
```

- Windows konsolunda Türkçe karakterler için önce `set PYTHONUTF8=1` (Git Bash: `export PYTHONUTF8=1`).
- Yerel headless Chrome ile Docker'daki Chrome birkaç piksel farklı çizebilir. Repodaki görüntüler Docker ortamında alınmıştır; yerelde `arac.yakala` çalıştırılırsa `veri/goruntuler/` tümüyle yerel görüntülerle değişir. İki ortamın görüntüleri hiçbir zaman karıştırılmaz. Örneğin Windows'ta yerel Chrome 159.0.8154.112 ile toplanan veride 68 görüntünün hepsi Docker'dakinden biraz farklı çıktı ve CLIP'in test F1'i 0.833 yerine 0.857 oldu; repodaki sayılar Docker ortamına aittir.

## Demo (yaklaşık 3 dakika)

1. Sunumdan önce `docker compose up -d` çalıştırılır.
2. Mağaza gösterilir: http://localhost:5000/urun/1, ardından aynı sayfa `?bozulma=buton_yok` ve `?bozulma=renk_tonu` ile.
3. http://localhost:8000 açılır, **urun + renk_tonu** seçilip "Karşılaştır"a basılır. İsteğe bağlı olarak http://localhost:7900 sekmesinde Selenium'un sayfayı açması izlenir. Ölçülen sonuç: piksel farkı **HATA** der (yanlış alarm); SSIM, CLIP ve DINOv2 **KOZMETİK** der.
4. Ardından **urun + buton_yok**: dört yöntem de **HATA** der.
5. Alt yarıya inilir: ana tablo, üç grafik ve bozulma bazında tablo ile "64 örnekte genel tablo böyle" denir.

Selenium'a ulaşılamazsa sayfa çökmez, kısa bir uyarı gösterir; alt yarıdaki toplu sonuçlar tek başına sunuma yeter.

## Sonuçlar

Test yarısında (32 örnek, tohum 42) hata sınıfı için ölçüldü. Son sütun 0–9 tohumlarıyla 10 farklı bölmenin F1 ortalaması ± standart sapmasıdır. Tablo `sonuclar/ozet.md` dosyasından alınmıştır.

| Yöntem | Precision | Recall | F1 | Doğruluk | F1 (10 tohum) |
| --- | --- | --- | --- | --- | --- |
| Piksel farkı | 0.552 | 1.000 | 0.711 | 0.594 | 0.600 ± 0.097 |
| SSIM | 0.593 | 1.000 | 0.744 | 0.656 | 0.718 ± 0.051 |
| CLIP | 0.750 | 0.938 | 0.833 | 0.812 | 0.842 ± 0.071 |
| DINOv2 | 0.727 | 1.000 | 0.842 | 0.812 | 0.845 ± 0.066 |
| CLIP (tam sayfa) | 0.593 | 1.000 | 0.744 | 0.656 | 0.656 ± 0.133 |
| DINOv2 (tam sayfa) | 0.667 | 0.875 | 0.757 | 0.719 | 0.792 ± 0.080 |
| Naif (piksel > 0) | 0.500 | 1.000 | 0.667 | 0.500 | 0.667 ± 0.000 |

Kısaca: değişen bölge üzerinde çalışan CLIP ve DINOv2 en yüksek F1'i verir; piksel farkı ve naif araç kozmetik örneklerin çoğunda yanlış alarm verir. Aynı modeller tam sayfada çalıştırıldığında F1 düşer. Bozulma bazında tablo ve grafikler: `sonuclar/ozet.md`, `sonuclar/*.png`.

## Tekrarlanabilirlik

- Sabit sürümler: `requirements-*.txt` (`==`), torch 2.16.0 CPU, Selenium imajı `4.55.0-20261212`, Chrome 159.0.8154.58.
- Modeller: `openai/clip-vit-base-patch32`, `facebook/dinov2-small`.
- Tohum 42 (ana bölme), 0–9 (sağlamlık), pencere 1280 × 1000, `--force-device-scale-factor=1`, gömülü DejaVu Sans fontu.
- Gürültü kontrolü sonucu `sonuclar/gurultu.json`, ortam bilgisi `sonuclar/ortam.json` içindedir.
- Compose ortamında yeniden toplanan 68 görüntü repodakilerle bayt bayt aynıdır. Embedding skorları işletim sistemleri arasında 7. ondalıkta değişebilir; kararlar ve metrikler değişmez.

## Repo yapısı ve iş bölümü

| Kişi | Sorumluluk | Dosyalar |
| --- | --- | --- |
| Kişi 1 | Mağaza ve veri | `magaza/`, `veri/etiketler.csv`, `docs/etiket_kurallari.md`, `tests/test_magaza.py` |
| Kişi 2 | Yakalama ve yöntemler | `arac/ayarlar.py`, `yakala.py`, `yontemler.py`, `modelleri_indir.py`, `arac/Dockerfile`, `veri/goruntuler/`, `tests/test_yontemler.py`, `tests/test_gurultu.py` |
| Kişi 3 | Değerlendirme ve sonuçlar | `arac/degerlendir.py`, `raporla.py`, `sonuc_sayfasi.py`, `arac/templates/`, `arac/static/`, `sonuclar/`, `tests/test_degerlendir.py` |
