# Yapay Zekâ ile Görsel Regresyon Testi

**Bir arayüzdeki görsel farkın gerçek bir hata mı yoksa kozmetik bir değişiklik mi olduğunu hangi yöntem daha iyi ayırır?** Bu repo, BLM7037 dersi (konu 03) için bu soruyu ölçen bir deneydir. Küçük bir kitapçı sitesi 16 farklı şekilde bilerek bozulur. Piksel farkı, SSIM, CLIP ve DINOv2 her bozuk sayfayı temiz hâliyle karşılaştırır ve kararları 64 etiketli örnek üzerinde ölçülür.

![Temiz sayfa, butonu kaybolmuş bozuk sayfa ve fark kutuları](docs/gorseller/kapak.png)

> **Kısa sonuç:** Değişen bölge üzerinde çalışan CLIP ve DINOv2 en yüksek F1'i verir (0.833 ve 0.842). Piksel farkı 16 kozmetik test örneğinin 13'ünde yanlış alarm verir (F1 0.711). "Her fark hatadır" diyen naif araç ise hepsinde yanlış alarm verir (precision 0.500).

## İçindekiler

1. [Proje hakkında](#proje-hakkında)
2. [Hızlı başlangıç](#hızlı-başlangıç)
3. [Nasıl çalışır](#nasıl-çalışır)
4. [Demo mağaza ve bozulmalar](#demo-mağaza-ve-bozulmalar)
5. [Dört yöntem](#dört-yöntem)
6. [Değerlendirme protokolü](#değerlendirme-protokolü)
7. [Kurulum](#kurulum)
8. [Komutlar](#komutlar)
9. [Demo](#demo)
10. [Sonuçlar ve nasıl okunur](#sonuçlar-ve-nasıl-okunur)
11. [Kod yapısı](#kod-yapısı)
12. [Tekrarlanabilirlik](#tekrarlanabilirlik)
13. [Sınırlılıklar](#sınırlılıklar)
14. [Sorun giderme](#sorun-giderme)
15. [Ekip, yapay zekâ kullanımı ve kaynaklar](#ekip-yapay-zekâ-kullanımı-ve-kaynaklar)

## Proje hakkında

Görsel regresyon testi, bir sayfanın yeni sürümünün ekran görüntüsünü eski sürümüyle karşılaştırır. Klasik araçlar piksel farkına bakar. Bu araçlar bir butonun kaybolmasını yakalar, ama yazı tipindeki bir piksellik kaymaya da alarm verir. Sonuçta ekip alarmları görmezden gelmeye başlar.

| | |
| --- | --- |
| **Araştırma sorusu** | Piksel farkı, SSIM, CLIP (ViT-B/32) ve DINOv2 (small), anlamlı arayüz hatalarını kozmetik farklılıklardan ne kadar doğru ayırır? |
| **Hipotez** | Piksel farkı (baseline) kozmetik değişikliklerde çok yanlış alarm verir. Embedding yöntemleri (CLIP, DINOv2) aynı recall'da daha yüksek precision ve F1 sağlar. |
| **Veri** | 4 sayfa × 16 bozulma = 64 örnek; 32 hata, 32 kozmetik |
| **Ölçüt** | Pozitif sınıf "hata". Precision, recall ve F1 hep bu sınıf için hesaplanır. |
| **Baseline** | Piksel farkı ve hiçbir şey öğrenmeyen "piksel farkı > 0 ise hata" aracı |

Ayrıntılı plan [docs/PLAN.md](docs/PLAN.md), etiketleme kuralları [docs/etiket_kurallari.md](docs/etiket_kurallari.md) dosyasındadır.

## Hızlı başlangıç

Docker Desktop açıkken:

```bash
git clone <repo-adresi> && cd blm7037-ai-gorsel-regresyon-testi
docker compose up -d --build
```

Ardından tarayıcıda şu adresleri açın:

- http://localhost:8000: sonuç sayfası (canlı karşılaştırma ve toplu sonuçlar)
- http://localhost:5000/urun/1?bozulma=buton_yok: bozulmuş mağaza sayfası

Veri ve sonuçlar repoda hazır gelir. Sonuç sayfasını açmak için hiçbir şeyi yeniden hesaplamak gerekmez.

## Nasıl çalışır

Sistem dört adımlık düz bir hattır. Her adımın çıktısı bir dosyadır ve bir sonraki adımın girdisidir.

```mermaid
flowchart LR
    M["Mağaza<br/>magaza/app.py<br/>:5000"] -->|"?bozulma=ad"| S["Selenium Chrome<br/>:4444"]
    S -->|"yakala.py<br/>1280×1000 PNG"| V[("veri/goruntuler/<br/>4 temiz + 64 bozuk")]
    E[("veri/etiketler.csv<br/>64 etiket")] --> D
    V --> D["degerlendir.py<br/>6 skor, eşik, P/R/F1"]
    D --> R[("sonuclar/<br/>CSV, JSON, PNG")]
    R --> P["Sonuç sayfası<br/>sonuc_sayfasi.py<br/>:8000"]
    S -.->|canlı karşılaştırma| P
```

1. **Mağaza** sayfayı URL'deki `bozulma` parametresine göre bozuk çizer.
2. **Yakalama** (`python -m arac.yakala`) önce gürültü kontrolü yapar. Aynı sayfanın 3 çekimi piksel piksel aynı değilse durur. Aynıysa her sayfanın temiz hâlini ve 16 bozuk hâlini kaydeder.
3. **Değerlendirme** (`python -m arac.degerlendir`) her temiz–bozuk çifti için skorları hesaplar. Ardından eşikleri seçer, metrikleri ölçer ve grafikleri çizer.
4. **Sonuç sayfası** toplu sonuçları gösterir ve seçilen bir bozulmayı o anda yeniden çekip karşılaştırır.

## Demo mağaza ve bozulmalar

"Köşe Kitapçı" 4 sayfalık, veritabanı olmayan küçük bir Flask uygulamasıdır. Kararlı ekran görüntüsü için animasyon, saat, sayaç ya da rastgele öğe yoktur. Font (DejaVu Sans) mağazanın içine gömülüdür. Böylece sayfa her makinede aynı yazı tipiyle çizilir.

![Mağazanın dört sayfası](docs/gorseller/magaza_sayfalari.png)

Her sayfada aynı CSS sınıfları vardır: `.ust-menu`, `h1`, `.gorsel`, `.fiyat`, `.ana-buton`, `.icerik`, `.alt-bilgi`. `?bozulma=<ad>` parametresi `<body>` etiketine `bozulma-<ad>` sınıfını ekler. Her bozulma [magaza/static/bozulmalar.css](magaza/static/bozulmalar.css) içinde tek bir kuraldır, bu yüzden dört sayfanın hepsine aynı şekilde uygulanır. Tek istisna `gorsel_kirik`: şablon görselin adresini var olmayan bir dosyaya çevirir. Bilinmeyen bir bozulma adı 400 döndürür.

| Bozulma | Etiket | CSS kuralı | Neden bu etiket |
| --- | --- | --- | --- |
| `buton_yok` | hata | `.ana-buton { visibility: hidden }` | Kullanıcı ana işlemi yapamaz |
| `menu_yok` | hata | `.ust-menu { display: none }` | Gezinme kaybolur, sayfa yukarı kayar |
| `metin_tasmasi` | hata | `h1 { white-space: nowrap; width: 40px; overflow: visible }` | Başlık kutusundan taşar, yanındakiyle çakışır |
| `ust_uste_binme` | hata | `.ana-buton { position: relative; top: -48px }` | Buton fiyatın üstüne biner |
| `gorsel_kirik` | hata | şablonda görsel adresi bozulur | Kırık görsel simgesi görünür |
| `fiyat_okunmaz` | hata | `.fiyat { color: #eeeeee }` | Fiyat arka planla neredeyse aynı renkte |
| `duzen_bozuk` | hata | `.icerik { width: 35% }` | İçerik dar bir sütuna sıkışır |
| `baslik_kesik` | hata | `h1 { height: 10px; overflow: hidden }` | Başlığın yalnızca üst kenarı kalır |
| `renk_tonu` | kozmetik | `.ana-buton { filter: hue-rotate(20deg) }` | Butonun rengi hafifçe değişir |
| `kayma_1px` | kozmetik | `.icerik { transform: translateX(1px) }` | Göz fark etmez, pikseller değişir |
| `kose_yuvarlama` | kozmetik | `.ana-buton, .gorsel { border-radius: 10px }` | Köşeler biraz daha yuvarlak |
| `golge` | kozmetik | `.gorsel { box-shadow: 0 2px 6px rgba(0,0,0,.15) }` | Hafif gölge |
| `harf_araligi` | kozmetik | `body { letter-spacing: .3px }` | Metinler hafif genişler |
| `kalin_baslik` | kozmetik | `h1 { font-weight: 700 }` | Başlık kalınlaşır |
| `dolgu` | kozmetik | `.ana-buton { padding: 12px 22px }` | Buton birkaç piksel büyür |
| `arka_plan_tonu` | kozmetik | `body { background: #f3f1ec }` | Arka plan tonu hafifçe değişir |

Aşağıdaki galeri ürün detayı sayfasındaki 16 bozulmanın tamamını gösterir. Görseller gerçek veri setinden alınmıştır. Küçük farklarda farkın olduğu bölge yakından, sayfaya yayılan farklarda sayfanın tamamı gösterilir.

![Ürün detayı sayfasında 16 bozulma: temiz ve bozuk yan yana](docs/gorseller/bozulma_galerisi.png)

**Etiket kuralı:** Kullanıcının bir işlemi yapmasını engelleyen, bilgiyi okunmaz kılan ya da öğeleri üst üste bindiren veya kaybettiren her fark **hata**dır. İçerik ve işlev aynı kalıp yalnızca renk tonu, birkaç piksellik konum veya boyut, köşe, gölge ya da yazı kalınlığı değişiyorsa fark **kozmetik**tir.

### Kararlı ekran görüntüsü

- Görünen alan tam 1280 × 1000 piksel, `--force-device-scale-factor=1`, `--hide-scrollbars`. Tarayıcının araç çubuğu görünen alanı küçülttüğü için [arac/yakala.py](arac/yakala.py) pencereyi ölçüp düzeltir. Sonuç 1280 × 1000 değilse durur.
- Sayfa hazır olunca çekilir: `.alt-bilgi` öğesi beklenir, ardından `document.fonts.ready` ve tüm görsellerin yüklendiği kontrol edilir. `time.sleep` kullanılmaz.
- **Gürültü kontrolü:** her sayfa 3 kez çekilir ve çekimler arasındaki en büyük piksel farkı [sonuclar/gurultu.json](sonuclar/gurultu.json) dosyasına yazılır. Bu çalışmada fark **0**'dır. Yani ölçülen her fark gürültüden değil, bozulmadan gelir.

## Dört yöntem

Her yöntem [arac/yontemler.py](arac/yontemler.py) içinde iki görüntü alıp tek bir sayı döndüren bir fonksiyondur. Sayı büyüdükçe fark büyür; 0 hiç fark yok demektir. "Hata mı, kozmetik mi?" kararını fonksiyon vermez, değerlendirmede seçilen eşik verir.

| Fonksiyon | Skor | Kütüphane |
| --- | --- | --- |
| `piksel_farki(a, b)` | En az bir renk kanalı farklı olan piksellerin oranı | NumPy |
| `ssim_farki(a, b)` | 1 − SSIM, gri tonlamalı tam sayfada | scikit-image |
| `clip_mesafesi(a, b)` | 1 − kosinüs benzerliği, CLIP ViT-B/32 görüntü embedding'leri (`openai/clip-vit-base-patch32`) | transformers, torch (CPU) |
| `dino_mesafesi(a, b)` | 1 − kosinüs benzerliği, DINOv2 small CLS embedding'leri (`facebook/dinov2-small`) | transformers, torch (CPU) |

### Değişen bölge: embedding'ler neye bakar?

Modeller görüntüyü 224 × 224 olarak alır. 1280 × 1000'lik bir sayfa bu boyuta küçülünce kaybolan bir buton birkaç piksellik bir lekeye döner. Bu yüzden `degisen_bolge(a, b)` önce iki görüntünün farklı olduğu bölgeyi bulur: farklı piksellerin sınır kutusu, 16 piksel pay ile ve en az 224 × 224. CLIP ve DINOv2 iki görüntünün **bu aynı kesitini** karşılaştırır.

![Değişen bölge: tam sayfadaki kutu, modelin gördüğü kesit ve tam sayfanın küçültülmüş hâli](docs/gorseller/degisen_bolge.png)

Bir piksellik kayma gibi sayfaya yayılan bir fark neredeyse tüm sayfayı kapsar ve embedding'i pek değiştirmez. Kaybolan bir buton ise küçük bir kesitin anlamını tamamen değiştirir. Bu tercihin etkisini görmek için CLIP ve DINOv2 bir kez de **tam sayfada** çalıştırılır. Sonuç tablosunda bunlar "CLIP (tam sayfa)" ve "DINOv2 (tam sayfa)" satırlarıdır.

> Not: embedding yöntemleri bölgeyi bulmak için piksel farkına dayanır. Bu, raporda geçerliliğe tehditler arasında anılır.

`fark_kutulari(a, b)` ise yalnızca gösterim içindir. Fark bölgelerini OpenCV ile bulup bozuk görüntünün üzerine kırmızı çerçeve çizer; skora katılmaz.

## Değerlendirme protokolü

Tüm yöntemler aynı 64 örnek, aynı bölme ve aynı eşik seçme kuralıyla ölçülür. Adil karşılaştırma bu üç şarta dayanır.

1. **Skorlar:** her örnek için 6 skor hesaplanır (4 yöntem ve 2 tam sayfa embedding) ve [sonuclar/skorlar.csv](sonuclar/skorlar.csv) dosyasına yazılır.
2. **Bölme:** örnekler etikete göre tabakalı olarak ikiye bölünür: 32 kalibrasyon, 32 test (`train_test_split`, `stratify`, `random_state=42`).
3. **Eşik:** kural "skor > eşik ise hata"dır. Aday eşikler kalibrasyon skorlarının ardışık ortalamalarıdır. Kalibrasyon F1'ini en yüksek yapan aday seçilir. Eşitlik olursa büyük eşik alınır, çünkü daha az yanlış alarm verir.
4. **Test:** eşikler test yarısına uygulanır ve precision, recall, F1, doğruluk ve karışıklık matrisi hesaplanır.
5. **Naif satır:** "piksel farkı > 0 ise hata" diyen klasik araç da tabloya eklenir.
6. **Sağlamlık:** bölme 0–9 tohumlarıyla 10 kez tekrarlanır ve F1'in ortalaması ile standart sapması raporlanır.
7. **Görülmemiş bozulma:** 2. adımdaki bölme örnek bazındadır, bu yüzden aynı bozulma türü hem kalibrasyonda hem testte bulunabilir. Bunun etkisini ölçmek için her turda bir bozulma türü (4 örnek) tamamen dışarıda bırakılır ve eşik kalan 15 türle seçilir. Eşikten bağımsız AUC de raporlanır.
8. **Bozulma bazında analiz:** tohum 42 eşikleri 64 örneğin tümüne uygulanır ve her yöntemin hangi bozulmada yanıldığı tabloya yazılır.

## Kurulum

### Docker ile (önerilen)

**Gerekenler**
- Docker Desktop (Compose v2).
- Yaklaşık 9 GB boş disk: araç imajı 4,8 GB (CPU torch ve imajın içindeki modeller), Selenium imajı 3,4 GB, mağaza imajı 0,2 GB.
- İlk kurulumda internet. `download.pytorch.org` (CPU torch) ve `huggingface.co` (model ağırlıkları) adreslerine erişim gerekir. Kurumsal bir ağ bu adresleri engelliyorsa modeller indirilemez.

```bash
docker compose up -d --build
```

İmaj bir kez kurulduktan sonra internet ve API anahtarı gerekmez. Modeller imajın içindedir ve `HF_HUB_OFFLINE=1` ile yalnızca oradan okunur.

| Servis | Adres | Görevi |
| --- | --- | --- |
| `magaza` | http://localhost:5000 | Demo mağaza (python:3.12-slim + Flask) |
| `selenium` | http://localhost:4444 · izleme: http://localhost:7900 (şifresiz) | Chrome 159, sabit etiket `selenium/standalone-chrome:4.55.0-20261212` |
| `arac` | http://localhost:8000 | Yakalama, değerlendirme, sonuç sayfası (python:3.12-slim + torch CPU + modeller) |

`veri/` ve `sonuclar/` klasörleri `arac` konteynerine bağlanır (volume). Konteynerde üretilen her dosya doğrudan repoya yazılır.

### Docker'sız yerel kurulum

Python 3.12 gerekir. Selenium Manager yerel Chrome'u kendisi bulur ya da indirir.

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-arac.txt
python -m arac.modelleri_indir       # CLIP ve DINOv2 ağırlıklarını indirir
flask --app magaza/app run           # ayrı bir terminalde açık kalır
```

> Yerel headless Chrome ile Docker'daki Chrome sayfayı birkaç piksel farklı çizebilir. Repodaki görüntüler Docker ortamında alınmıştır. Yerelde `arac.yakala` çalıştırılırsa `veri/goruntuler/` tümüyle yerel görüntülerle değişir. Windows'ta yerel Chrome ile toplanan veride görüntüler Docker'dakinden biraz farklı çıktı ve CLIP'in test F1'i 0.833 yerine 0.857 oldu. İki ortamın görüntüleri hiçbir zaman karıştırılmaz.

## Komutlar

| Amaç | Docker | Yerel |
| --- | --- | --- |
| Her şeyi başlat | `docker compose up -d --build` | `flask --app magaza/app run` |
| Veriyi yeniden topla | `docker compose exec arac python -m arac.yakala` | `python -m arac.yakala` |
| Sonuçları yeniden hesapla (~1 dk) | `docker compose exec arac python -m arac.degerlendir` | `python -m arac.degerlendir` |
| Etiket uyuşmasını hesapla | `docker compose exec arac python -m arac.uyusma` | `python -m arac.uyusma` |
| Sonuç sayfası | servis olarak hep açık | `python -m arac.sonuc_sayfasi` |
| Testler | `docker compose exec arac pytest` | `pytest` |
| Durdur | `docker compose down` | `Ctrl+C` |

Komutlar birbirine bağlıdır:
- `arac.yakala` önce gürültü kontrolünü çalıştırır. Fark 0'dan büyükse veri toplamadan durur.
- `arac.degerlendir` `veri/goruntuler/` içindeki görüntüleri okur ve `sonuclar/` içindeki tüm dosyaları yeniden yazar.
- Sonuç sayfası dosyaları her istekte yeniden okur, bu yüzden yeniden başlatmak gerekmez.

## Demo

Demo yaklaşık 3 dakika sürer ve tek bir sayfadan yürür.

**1. Hazırlık:** sunumdan önce `docker compose up -d` çalıştırılır.

**2. Mağaza:** http://localhost:5000/urun/1 açılır. Ardından aynı sayfa `?bozulma=buton_yok` ve `?bozulma=renk_tonu` ile gösterilir.

![Aynı sayfa: temiz, buton_yok, renk_tonu](docs/gorseller/demo_magaza.gif)

**3. Canlı karşılaştırma, kozmetik örnek:** http://localhost:8000 açılır. Sayfa olarak `urun`, bozulma olarak `renk_tonu` seçilir ve **Karşılaştır**'a basılır. İsterseniz http://localhost:7900 sekmesinde Selenium'un sayfayı açması izlenebilir. Ölçülen sonuç:
- **Piksel farkı:** HATA (yanlış alarm).
- **SSIM, CLIP ve DINOv2:** KOZMETİK.

![Sonuç sayfasında renk_tonu için canlı karşılaştırma](docs/gorseller/sonuc_canli.png)

**4. Canlı karşılaştırma, hata örneği:** aynı sayfa `buton_yok` ile karşılaştırılır. Dört yöntem de **HATA** der ve fark kutusu kaybolan butonun yerini gösterir.

**5. Toplu sonuçlar:** sayfanın alt yarısına inilir. Ana tablo, üç grafik ve bozulma bazında tablo ile "64 örnekte genel tablo böyle" denir.

Selenium'a ulaşılamazsa sayfa çökmez, kısa bir uyarı gösterir. Alt yarıdaki toplu sonuçlar tek başına sunuma yeter.

## Sonuçlar ve nasıl okunur

Tüm sayılar `sonuclar/` klasöründen gelir ve tekrar hesaplanarak doğrulanabilir.

### Ana tablo

Test yarısı (32 örnek, tohum 42), hata sınıfı. Son sütun 10 farklı bölmenin F1 ortalaması ± standart sapmasıdır.

| Yöntem | Precision | Recall | F1 | Doğruluk | F1 (10 tohum) |
| --- | --- | --- | --- | --- | --- |
| Piksel farkı | 0.552 | 1.000 | 0.711 | 0.594 | 0.600 ± 0.097 |
| SSIM | 0.593 | 1.000 | 0.744 | 0.656 | 0.718 ± 0.051 |
| CLIP | 0.750 | 0.938 | 0.833 | 0.812 | 0.842 ± 0.071 |
| DINOv2 | 0.727 | 1.000 | 0.842 | 0.812 | 0.845 ± 0.066 |
| CLIP (tam sayfa) | 0.593 | 1.000 | 0.744 | 0.656 | 0.656 ± 0.133 |
| DINOv2 (tam sayfa) | 0.667 | 0.875 | 0.757 | 0.719 | 0.792 ± 0.080 |
| Naif (piksel > 0) | 0.500 | 1.000 | 0.667 | 0.500 | 0.667 ± 0.000 |

> **Nasıl okunur**
> - **Precision:** yöntemin HATA dediklerinin kaçı gerçekten hata. Düşükse yöntem çok yanlış alarm verir.
> - **Recall:** gerçek hataların kaçı yakalandı. Düşükse yöntem hata kaçırır.
> - **F1:** ikisinin harmonik ortalaması. Tek sayıyla karşılaştırma için kullanılır.
> - **F1 (10 tohum):** tek bir şanslı bölmeye güvenmemek için. Standart sapma büyükse sonuç bölmeye duyarlıdır.
> - **Naif satır:** bütün farklara HATA der. Recall'u 1, precision'ı 0.5'tir. Yanlış alarm sorununu tek satırda gösterir.

**Bulgular**
- **Embedding'ler en iyisi:** CLIP ve DINOv2, piksel farkının recall'una yakın kalırken precision'ı 0.55'ten 0.73–0.75'e çıkarır.
- **Kesit tercihi önemli:** aynı modeller tam sayfada çalıştırıldığında F1 0.83–0.84'ten 0.74–0.76'ya düşer.
- **SSIM ara bir yerde kalır:** piksel farkından az, embedding'lerden çok yanlış alarm verir.

### Görülmemiş bozulma türü

Eşik, test edilen bozulma türü hiç görülmeden seçilir. Tablo 64 örneğin tümünü kapsar.

| Yöntem | Precision | Recall | F1 | AUC |
| --- | --- | --- | --- | --- |
| Piksel farkı | 0.453 | 0.750 | 0.565 | 0.606 |
| SSIM | 0.553 | 0.812 | 0.658 | 0.793 |
| CLIP | 0.757 | 0.875 | 0.812 | 0.948 |
| DINOv2 | 0.794 | 0.844 | 0.818 | 0.923 |
| CLIP (tam sayfa) | 0.561 | 0.719 | 0.630 | 0.836 |
| DINOv2 (tam sayfa) | 0.750 | 0.750 | 0.750 | 0.854 |

> **Nasıl okunur:** F1 ana tablodaki 10 tohum ortalamasından düşükse fark, aynı türün iki yarıda da bulunmasının etkisine işaret eder. Yöntemlerin genel sıralaması korunur: bölge üzerinde çalışan CLIP ve DINOv2 yine öndedir. **AUC**, rastgele bir hatanın rastgele bir kozmetik örnekten yüksek skor alma olasılığıdır; 0,5 rastgele seçim demektir.

### Skor dağılımı

![Her yöntem için hata ve kozmetik örneklerin skorları ve seçilen eşik](sonuclar/skor_dagilimi.png)

> **Nasıl okunur:** her nokta bir örnektir; kırmızı noktalar hata, mavi noktalar kozmetik örneklerdir. Dikey eksen logaritmiktir. Kesikli çizgi tohum 42 ile seçilen eşiktir ve çizginin üstü HATA kararıdır. İyi bir yöntemde kırmızı noktalar çizginin üstünde, maviler altında toplanır. Piksel farkında maviler çizginin üstüne taşar, CLIP ve DINOv2'de iki renk belirgin biçimde ayrılır.

### F1 karşılaştırması

![Yöntemlere göre test F1](sonuclar/f1_karsilastirma.png)

> **Nasıl okunur:** çubuk tohum 42 bölmesindeki test F1'idir. Siyah hata çubuğu 10 farklı bölmenin standart sapmasıdır; uzun çubuk, sonucun bölmeye göre değiştiğini gösterir.

### Karışıklık matrisleri

![Her yöntem için karışıklık matrisi](sonuclar/karisiklik_matrisleri.png)

> **Nasıl okunur:** satırlar gerçek etiket, sütunlar tahmindir ve her matriste 32 test örneği vardır.
> - **Sağ üst hücre:** yanlış alarm (kozmetik örneğe HATA denmiş).
> - **Sol alt hücre:** kaçırılan hata.
> - **Köşegen:** doğru kararlar.
>
> Piksel farkı 16 kozmetik örneğin 13'ünde alarm verir. CLIP'te bu sayı 5, DINOv2'de 6'dır. CLIP bir hatayı kaçırır.

### Bozulma bazında yanlışlar

![Bozulma bazında yanlış sayısı tablosu](docs/gorseller/sonuc_bozulma_tablosu.png)

> **Nasıl okunur:** her hücre, o bozulmanın 4 sayfasından kaçında yöntemin yanıldığını gösterir; renk koyulaştıkça yanlış artar. Hata satırında yanlış, kaçırılan hata demektir. Kozmetik satırında yanlış, yanlış alarm demektir.

Bu tablo "yöntem bu örneği neden kaçırdı?" sorusunu cevaplar:
- **Piksel farkının yanlış alarmları:** 8 kozmetik bozulmanın 7'sinde dört sayfanın hepsinde alarm verir. `renk_tonu`, `golge` ve `arka_plan_tonu` örneklerinin hiçbirini CLIP ve DINOv2 hata saymaz.
- **`kayma_1px`:** piksel farkı, SSIM ve CLIP (tam sayfa) dört sayfada da yanılır; kesit kullanan CLIP ve DINOv2 hiç yanılmaz.
- **`kose_yuvarlama` ve `kalin_baslik`:** embedding'leri en çok zorlayan kozmetik bozulmalardır. Yuvarlanan köşe ya da kalınlaşan başlık küçük bir kesitin görünümünü belirgin biçimde değiştirir.
- **`metin_tasmasi`:** DINOv2 (tam sayfa) dört sayfada da kaçırır. Küçültülmüş tam sayfada taşan birkaç harf neredeyse görünmez.

Aynı tablo Markdown olarak [sonuclar/ozet.md](sonuclar/ozet.md) dosyasındadır ve rapora doğrudan kopyalanabilir.

## Kod yapısı

```text
.
├── magaza/                     # Demo mağaza (Flask, :5000)
│   ├── app.py                  # rotalar, kitap listesi, BOZULMALAR sözlüğü
│   ├── templates/              # base, anasayfa, urunler, urun, sepet
│   └── static/                 # style.css, bozulmalar.css, gömülü font, SVG kapaklar
├── arac/                       # Test aracı
│   ├── ayarlar.py              # adresler, pencere, tohum, sayfalar, etiket okuyucu
│   ├── yakala.py               # Selenium, ekran görüntüsü, gürültü kontrolü, veri toplama
│   ├── yontemler.py            # piksel, SSIM, CLIP, DINOv2, değişen bölge, fark kutuları
│   ├── degerlendir.py          # skorlar, eşik seçimi, P/R/F1, 10 tohum, bozulma bazında analiz
│   ├── uyusma.py               # etiketleyiciler arası uyuşma oranı ve Fleiss kappa
│   ├── raporla.py              # ozet.md tabloları ve üç grafik
│   ├── sonuc_sayfasi.py        # sonuç sayfası (Flask, :8000)
│   ├── modelleri_indir.py      # imaj kurulurken modelleri indirir
│   ├── templates/sonuc.html, static/sonuc.css
│   └── Dockerfile
├── veri/
│   ├── etiketler.csv           # sayfa, bozulma, etiket, gerekce (64 satır)
│   ├── etiketle.html           # bağımsız etiketleme formu (tarayıcıda açılır)
│   └── goruntuler/             # <sayfa>__temiz.png ve <sayfa>__<bozulma>.png (68 PNG)
├── sonuclar/                   # skorlar, eşikler, metrikler, özet, ortam, grafikler
├── tests/                      # pytest
├── docs/                       # plan, etiket kuralları, README görselleri
├── docker-compose.yml
└── requirements-magaza.txt, requirements-arac.txt
```

Kod, her kişinin kendi dosyasını sunumda satır satır anlatabileceği kadar sadedir:
- Düz fonksiyonlar kullanılır ve adları Türkçedir.
- Her dosya 150 satırın altındadır.
- Yorumlar kısadır ve yalnızca koddan anlaşılmayan "neden"i açıklar.

### Ana fonksiyonlar

| Modül | Fonksiyon | Ne yapar |
| --- | --- | --- |
| `magaza/app.py` | `sayfa_ciz` | Şablonu URL'deki bozulmayla çizer; bilinmeyen bozulmada 400 döner |
| `arac/yakala.py` | `surucu_ac` | Docker Selenium'a ya da yerel headless Chrome'a bağlanır, görünen alanı 1280 × 1000 yapar |
| | `ekran_al` | Sayfayı açar, font ve görsellerin yüklenmesini bekler, PNG döndürür |
| | `gurultu_kontrolu` | Her sayfayı 3 kez çeker, en büyük piksel farkını döndürür |
| | `veri_topla` | Gürültü kontrolünden sonra 68 görüntüyü kaydeder |
| `arac/yontemler.py` | `piksel_farki`, `ssim_farki`, `clip_mesafesi`, `dino_mesafesi` | Dört yöntem; iki görüntü alır, bir skor döndürür |
| | `degisen_bolge` | Farklı piksellerin kutusu, 16 px pay, en az 224 × 224 |
| | `fark_kutulari` | Gösterim için kırmızı fark çerçeveleri |
| `arac/degerlendir.py` | `skorlari_hesapla` | 64 örnek × 6 skor → `skorlar.csv` |
| | `esik_sec` | Kalibrasyon F1'ini en yüksek yapan eşik; eşitlikte büyük olan |
| | `bol`, `tek_bolme` | Tabakalı 32/32 bölme ve bir tohum için eşik + metrikler |
| | `gorulmemis_bozulma` | Bir bozulma türünü dışarıda bırakarak F1 ve eşiksiz AUC |
| `arac/uyusma.py` | `uyusma_hesapla` | Üç kişinin etiketlerinden uyuşma oranı ve kappa |
| `arac/raporla.py` | `ozet_yaz`, `grafikleri_ciz` | `ozet.md` ve üç PNG grafik |
| `arac/sonuc_sayfasi.py` | `ekranlari_al`, `canli_karsilastir` | Canlı çekim, skorlar ve eşiklerle karar |

### Üretilen dosyalar

| Dosya | İçerik |
| --- | --- |
| `veri/goruntuler/*.png` | 4 temiz ve 64 bozuk ekran görüntüsü, 1280 × 1000 |
| `sonuclar/skorlar.csv` | `sayfa, bozulma, etiket, piksel, ssim, clip, dino, clip_tam, dino_tam` |
| `sonuclar/esikler.json` | Tohum 42 ile seçilen eşikler; canlı demo da bunları kullanır |
| `sonuclar/metrikler.json` | Her yöntem için P/R/F1, doğruluk, karışıklık matrisi, 10 tohumun F1'leri, görülmemiş bozulma sonuçları ve bozulma bazında yanlışlar |
| `sonuclar/ozet.md` | Rapora kopyalanacak Markdown tabloları |
| `sonuclar/ortam.json` | Python, paket ve Chrome sürümleri, model adları, tohumlar, tarih |
| `sonuclar/gurultu.json` | Gürültü kontrolünün sonucu |
| `sonuclar/*.png` | Üç grafik |
| `sonuclar/canli/` | Son canlı karşılaştırmanın görüntüleri (repoya eklenmez) |

### Testler

| Dosya | Ne test eder |
| --- | --- |
| `tests/test_magaza.py` | 4 sayfa 200 döner; 16 bozulmanın her biri `<body>` sınıfını ekler; `gorsel_kirik` görsel adresini bozar; bilinmeyen bozulma 400 döner; `etiketler.csv` 64 satır, 32 hata, 32 kozmetik |
| `tests/test_yontemler.py` | Aynı görüntüde skorlar 0; boyanan karede piksel ve SSIM > 0; değişen bölge kareyi kapsar ve en az 224 × 224; fark kutusu çizilir; CLIP/DINOv2 mesafeleri > 0 (modeller yoksa atlanır) |
| `tests/test_degerlendir.py` | Mükemmel ayrılan veride F1 = 1; eşitlikte büyük eşik; bölme 32/32 ve tabakalı; aynı tohum aynı bölme; sonuç sayfası 200 döner |
| `tests/test_uyusma.py` | Tam uyuşma, tek uyuşmazlık (kappa elle hesaplandı) ve eksik etikette durma |
| `tests/test_gurultu.py` | Selenium ile her sayfanın 3 çekimi birebir aynı (Selenium yoksa atlanır) |

Docker'da `docker compose exec arac pytest` ile 86 testin tamamı çalışır.

## Tekrarlanabilirlik

- **Sabit sürümler:**
  - `requirements-*.txt` dosyalarında `==` ile.
  - torch 2.16.0 CPU.
  - Selenium imajı `4.55.0-20261212`, Chrome 159.0.8154.58.
- **Sabit parametreler:**
  - Tohum 42 (ana bölme) ve 0–9 (sağlamlık).
  - Pencere 1280 × 1000, `--force-device-scale-factor=1`.
  - Gömülü DejaVu Sans fontu.
  - Modeller `openai/clip-vit-base-patch32` ve `facebook/dinov2-small`.
- **Kanıt dosyaları:** [sonuclar/ortam.json](sonuclar/ortam.json) ve [sonuclar/gurultu.json](sonuclar/gurultu.json).
- **Doğrulama:**
  - Compose ortamında yeniden toplanan 68 görüntü repodakilerle bayt bayt aynıdır.
  - Konteynerde yeniden hesaplanan metrikler aynıdır.
  - Embedding skorları işletim sistemleri arasında 7. ondalıkta değişebilir; kararlar ve metrikler değişmez.

## Sınırlılıklar

- Bozulmalar yapay ve tek bir CSS kuralıdır; gerçek hataların çeşitliliğini tam temsil etmez.
- Tek mağaza, tek tarayıcı (Chrome) ve tek pencere boyutu kullanılır.
- 64 örnek küçüktür; 10 tohumlu tekrar bu yüzden raporlanır.
- Etiketleri araştırmacıların kendisi koyar. Uyuşma `python -m arac.uyusma` ile ölçülür; üç kişinin etiket dosyaları henüz eklenmedi.
- 64 örnek 16 bozulma türünden gelir ve tam bağımsız değildir; ana bölmede aynı tür iki yarıda da bulunabilir.
- Embedding yöntemleri bölgeyi bulmak için piksel farkına dayanır.
- Canlı demonun eşikleri, verinin toplandığı Docker ortamından gelir.

## Sorun giderme

| Belirti | Çözüm |
| --- | --- |
| `Görünen alan (…) oldu, (1280, 1000) olmalıydı` | Tarayıcı penceresi ekrana sığmıyor. Docker'da `docker-compose.yml` içindeki `SE_SCREEN_WIDTH/HEIGHT` ayarı bunun içindir. |
| Sonuç sayfasında "Canlı karşılaştırma yapılamadı" | `docker compose ps` ile servislere bakın. Selenium'un hazır olduğunu http://localhost:4444/status adresinde `"ready": true` olarak görün. |
| Windows'ta `UnicodeEncodeError` | Konsol Türkçe karakterleri yazamıyor. Git Bash'te `export PYTHONUTF8=1`, cmd'de `set PYTHONUTF8=1`. |
| Port zaten kullanımda (5000, 8000, 4444, 7900) | Yerelde çalışan Flask ya da başka bir Selenium'u kapatın. |
| İmaj kurulurken model ya da torch indirilemiyor | `huggingface.co` ve `download.pytorch.org` erişimini kontrol edin. |
| Yerelde sayılar repodakinden biraz farklı | Beklenen bir durumdur: yerel Chrome farklı çizer. Repodaki sonuçlar Docker ortamına aittir. |

## Ekip, yapay zekâ kullanımı ve kaynaklar

**İş bölümü.** Kodu dosya bazında üç kişi sahiplenir ve her kişi kendi kısmını sunumda anlatır.

| Kişi | Sorumluluk | Dosyalar |
| --- | --- | --- |
| Kişi 1 | Mağaza ve veri | `magaza/`, `veri/etiketler.csv`, `docs/`, `tests/test_magaza.py` |
| Kişi 2 | Yakalama ve yöntemler | `arac/ayarlar.py`, `yakala.py`, `yontemler.py`, `modelleri_indir.py`, `arac/Dockerfile`, `veri/goruntuler/`, `tests/test_yontemler.py`, `tests/test_gurultu.py` |
| Kişi 3 | Değerlendirme ve sonuçlar | `arac/degerlendir.py`, `raporla.py`, `sonuc_sayfasi.py`, `arac/templates/`, `arac/static/`, `sonuclar/`, `tests/test_degerlendir.py` |

**Yapay zekâ kullanımı.** Kod, [docs/PLAN.md](docs/PLAN.md) dosyasındaki plan prompt olarak verilerek Claude Code ile yazılmıştır. Deneyde kullanılan CLIP ve DINOv2 de birer yapay zekâ modelidir. Ayrıntılı beyan raporun ekindedir.

**Temel kaynaklar**
- Wang, Bovik, Sheikh, Simoncelli. *Image quality assessment: from error visibility to structural similarity.* IEEE TIP, 2004 (SSIM).
- Radford ve ark. *Learning Transferable Visual Models From Natural Language Supervision.* ICML, 2021 (CLIP).
- Oquab ve ark. *DINOv2: Learning Robust Visual Features without Supervision.* TMLR, 2024 (DINOv2).
- Dosovitskiy ve ark. *An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale.* ICLR, 2021 (ViT).
- Zhang ve ark. *The Unreasonable Effectiveness of Deep Features as a Perceptual Metric.* CVPR, 2018.
- Alégroth, Feldt, Ryrholm. *Visual GUI testing in practice: challenges, problems and limitations.* Empirical Software Engineering, 2015.
