# Görsel regresyon testi: yeni uygulama planı

Dec 19, 2026 · @mali

## Özet ve kapsam

Bu plan eski VisionGuard planının yerini alır. Proje artık bir ürün değil, yönergedeki konu 03’ün istediği **deney**dir: dört karşılaştırma yönteminin gerçek arayüz hatalarını kozmetik farklardan ne kadar iyi ayırdığı 64 etiketli örnek üzerinde ölçülür.

**Araştırma sorusu.** Piksel farkı, SSIM, CLIP (ViT-B/32) ve DINOv2 (small) yöntemleri, anlamlı arayüz hatalarını kozmetik farklılıklardan ne kadar doğru ayırır?

**Hipotez.** Piksel farkı (baseline) kozmetik değişikliklerde çok yanlış alarm verir. Embedding yöntemleri (CLIP, DINOv2), aynı recall’da daha yüksek precision ve F1 sağlar.

**Kapsamda olanlar**

- 4 sayfalık küçük bir Flask kitapçı mağazası. Bozulmalar URL parametresiyle açılır, örneğin `?bozulma=buton_yok`.
- 16 bozulma (8 hata, 8 kozmetik) × 4 sayfa = 64 etiketli örnek ve yazılı etiket kuralları.
- Selenium ile ekran görüntüsü, gürültü kontrolü (değişmeyen sayfanın 3 çekimi aynı çıkar).
- Dört yöntem, her biri tek bir fonksiyon.
- Eşik verinin bir yarısında seçilir, ölçüm diğer yarısında yapılır. P/R/F1 tablosu, karışıklık matrisleri ve 3 grafik üretilir.
- Canlı karşılaştırma ve toplu sonuçları gösteren tek bir sonuç sayfası.
- Docker Compose: mağaza, Selenium Chrome ve test aracı. Model ağırlıkları imajın içindedir, API anahtarı ve demo günü internet gerekmez.

**Kapsam dışı:** LLM ile karar ve API anahtarları, olay yaşam döngüsü, CI, SonarQube, admin paneli, karar kuralları ve sunum.

**Yönergedeki maddelerin karşılığı**

| Yönerge maddesi | Plandaki karşılığı |
| --- | --- |
| Açık araştırma sorusu ve hipotez | Yukarıdaki soru ve hipotez |
| En az bir baseline ile adil karşılaştırma | Piksel farkı baseline; tüm yöntemler aynı örnekler ve aynı eşik seçme kuralıyla ölçülür |
| Kontrollü görsel bozulmalar | 16 bozulma, URL parametresiyle açılır |
| Etiketli örnekler, P/R/F1 analizi | 64 örnek, `etiketler.csv`, P/R/F1 ve karışıklık matrisleri |
| Doğru hata tespiti ve yanlış alarm analizi | Karışıklık matrisleri ve “her fark hatadır” diyen naif satır |
| Tekrarlanabilirlik (sürümler, parametreler, tohum) | Docker, sabit sürümler, tohum 42, `ortam.json` ve 10 tohumlu tekrar |
| Ölçüm verileri ve grafikler | `sonuclar/` klasörü: CSV, JSON ve PNG |
| 5+ akademik kaynak, AI kullanım beyanı | Rapor taslağı bölümü |
| Kod ve README | Repo yapısı ve README |

## Akış ve repo yapısı

Sistem dört adımlık düz bir hattır; her adımın çıktısı bir sonrakinin girdisidir ve repoda saklanır.

1. **Mağaza** (`magaza/`): sayfa, URL’deki `bozulma` parametresine göre bozuk hâliyle çizilir.
2. **Yakalama** (`arac/yakala.py`): Selenium her sayfanın temiz hâlini ve 16 bozuk hâlini çeker, `veri/goruntuler/` klasörüne PNG olarak yazar.
3. **Değerlendirme** (`arac/degerlendir.py`): dört yöntem her temiz–bozuk çifti için bir fark skoru üretir. Eşikler seçilir, P/R/F1 hesaplanır, grafikler `sonuclar/` klasörüne yazılır.
4. **Sonuç sayfası** (`arac/sonuc_sayfasi.py`): toplu sonuçları gösterir ve seçilen bir bozulmayı canlı karşılaştırır.

Toplam 8 Python modülü ve 4 test dosyası vardır (grafik ve Markdown çıktısı 150 satır sınırı için `raporla.py` dosyasına ayrıldı); her dosya 150 satırın altında kalır.

```text
gorsel-regresyon/
├── magaza/                      # Kişi 1
│   ├── app.py                   # Flask rotaları, ürün listesi, BOZULMALAR sözlüğü
│   ├── templates/               # base, anasayfa, urunler, urun, sepet
│   ├── static/style.css         # mağazanın normal görünümü
│   ├── static/bozulmalar.css    # her bozulma tek bir CSS kuralı
│   ├── static/fonts/            # DejaVuSans.ttf, DejaVuSans-Bold.ttf (gömülü font)
│   ├── static/img/              # kitap kapakları (basit SVG)
│   └── Dockerfile
├── veri/
│   ├── etiketler.csv            # Kişi 1: sayfa, bozulma, etiket, gerekçe
│   └── goruntuler/              # Kişi 2: 4 temiz + 64 bozuk PNG (repoda tutulur)
├── arac/
│   ├── ayarlar.py               # Kişi 2: adresler, pencere boyutu, tohum, sayfa listesi
│   ├── yakala.py                # Kişi 2: Selenium, ekran görüntüsü, gürültü kontrolü, veri toplama
│   ├── yontemler.py             # Kişi 2: piksel, SSIM, CLIP, DINOv2, değişen bölge, fark kutuları
│   ├── degerlendir.py           # Kişi 3: skorlar, eşik, P/R/F1, 10 tohum
│   ├── raporla.py               # Kişi 3: ozet.md tabloları ve üç grafik
│   ├── sonuc_sayfasi.py         # Kişi 3: Flask sonuç sayfası (:8000)
│   ├── templates/sonuc.html     # Kişi 3
│   ├── modelleri_indir.py       # Kişi 2: imaj kurulurken modelleri indirir
│   └── Dockerfile
├── sonuclar/                    # Kişi 3: skorlar.csv, esikler.json, metrikler.json,
│                                #   ozet.md, ortam.json, *.png (repoda tutulur)
├── tests/
│   ├── test_magaza.py           # Kişi 1
│   ├── test_yontemler.py        # Kişi 2
│   ├── test_gurultu.py          # Kişi 2 (Selenium gerekir)
│   └── test_degerlendir.py      # Kişi 3
├── docs/etiket_kurallari.md     # Kişi 1
├── docker-compose.yml
├── requirements-magaza.txt
├── requirements-arac.txt
└── README.md
```

`veri/goruntuler/` ve `sonuclar/` repoya eklenir. Böylece kimse veriyi yeniden toplamadan sonuç sayfasını açabilir ve rapordaki sayıları doğrulayabilir.

## Demo mağaza, bozulmalar ve etiketler

Mağaza “Köşe Kitapçı” adlı küçük bir kitapçıdır: 4 sayfa, 6 kitap, veritabanı yok. Ürünler `app.py` içinde düz bir listedir.

| Sayfa | Adres | Ortak öğeler |
| --- | --- | --- |
| Ana sayfa | `/` | üst menü, başlık, öne çıkan kitabın görseli ve fiyatı, “Kitaplara göz at” butonu, alt bilgi |
| Ürünler | `/urunler` | üst menü, başlık, 6 kitaplık ızgara, her kartta görsel, ad, fiyat, “Sepete ekle” |
| Ürün detayı | `/urun/1` | üst menü, başlık, büyük görsel, açıklama, fiyat, “Sepete ekle” butonu |
| Sepet | `/sepet` | üst menü, başlık, 2 kitaplık sabit sepet (küçük görselleriyle), toplam fiyat, “Ödemeye geç” butonu |

Her sayfada aynı CSS sınıfları vardır: `.ust-menu`, `h1`, `.gorsel`, `.fiyat`, `.ana-buton`, `.icerik`, `.alt-bilgi`. Böylece her bozulma dört sayfanın hepsine uygulanır ve 16 × 4 = 64 örnek çıkar.

**Bozulmanın açılması.** `?bozulma=<ad>` parametresi `<body>` etiketine `bozulma-<ad>` sınıfını ekler. Her bozulma `bozulmalar.css` içinde tek bir kuraldır. Tek istisna `gorsel_kirik`: şablon görselin adresini var olmayan bir dosyaya çevirir. Bilinmeyen bir ad 400 döndürür. Sayfada saat, sayaç, rastgele öğe ya da animasyon yoktur.

**Bozulma kataloğu**

| Bozulma | Etiket | Uygulama | Neden bu etiket |
| --- | --- | --- | --- |
| `buton_yok` | hata | `.ana-buton { visibility: hidden }` | Kullanıcı ana işlemi yapamaz |
| `menu_yok` | hata | `.ust-menu { display: none }` | Gezinme kaybolur, sayfa yukarı kayar |
| `metin_tasmasi` | hata | `h1 { white-space: nowrap; width: 40px; overflow: visible }` | Başlık kutusundan taşar, yanındakiyle çakışır |
| `ust_uste_binme` | hata | `.ana-buton { position: relative; top: -48px }` | Buton metnin üstüne biner |
| `gorsel_kirik` | hata | şablonda görsel adresi bozulur | Kırık görsel simgesi görünür |
| `fiyat_okunmaz` | hata | `.fiyat { color: #eeeeee }` | Fiyat arka planla neredeyse aynı renkte |
| `duzen_bozuk` | hata | `.icerik { width: 35% }` | İçerik dar bir sütuna sıkışır |
| `baslik_kesik` | hata | `h1 { height: 10px; overflow: hidden }` | Başlığın üst yarısı kesilir |
| `renk_tonu` | kozmetik | `.ana-buton { filter: hue-rotate(20deg) }` | Butonun rengi hafifçe değişir |
| `kayma_1px` | kozmetik | `.icerik { transform: translateX(1px) }` | Göz fark etmez, pikseller değişir |
| `kose_yuvarlama` | kozmetik | `.ana-buton, .gorsel { border-radius: 10px }` | Köşeler biraz daha yuvarlak |
| `golge` | kozmetik | `.gorsel { box-shadow: 0 2px 6px rgba(0,0,0,.15) }` | Hafif gölge |
| `harf_araligi` | kozmetik | `body { letter-spacing: .3px }` | Metinler hafif genişler |
| `kalin_baslik` | kozmetik | `h1 { font-weight: 700 }` | Başlık biraz kalınlaşır |
| `dolgu` | kozmetik | `.ana-buton { padding: 12px 22px }` | Buton birkaç piksel büyür |
| `arka_plan_tonu` | kozmetik | `body { background: #f3f1ec }` | Arka plan tonu hafifçe değişir |

CSS değerleri başlangıç değeridir. Kodlama sırasında her bozulmanın ekran görüntüsüne bakılır: hata gözle açıkça görülmeli, kozmetik fark ise dikkatle bakınca seçilmelidir. Değer değişirse tablo ve `etiketler.csv` birlikte güncellenir.

**Etiket kuralları** (`docs/etiket_kurallari.md`)

- **Hata:** Kullanıcının bir işlemi yapmasını engelleyen, bilgiyi okunmaz kılan ya da öğeleri üst üste bindiren veya kaybettiren her fark.
- **Kozmetik:** İçerik ve işlev aynı kalır; yalnızca renk tonu, birkaç piksellik konum veya boyut, köşe, gölge ya da yazı kalınlığı değişir.
- **Pozitif sınıf** hatadır. P/R/F1 hep “hata” sınıfı için hesaplanır.

`etiketler.csv` sütunları: `sayfa, bozulma, etiket, gerekce`. 64 satırın 32’si hata, 32’si kozmetiktir. Üç kişi 64 örneği birbirinden bağımsız etiketler ve uyuşma oranı rapora yazılır. Uyuşmayan örnek çoğunluk oyuyla karara bağlanır.

## Ekran görüntüsü ve gürültü kontrolü

Aynı sayfanın üç çekimi piksel piksel aynı çıkmadan veri toplanmaz. Bu, ölçülen farkın gürültüden değil bozulmadan geldiğini kanıtlar.

**Kararlı çekim için ayarlar** (`arac/ayarlar.py`)

- Pencere 1280 × 1000, `--force-device-scale-factor=1`, `--hide-scrollbars`. Ekran görüntüsü yalnızca görünen alanı alır; sayfalar bu alana sığacak şekilde tasarlanır.
- Font `@font-face` ile mağazanın kendi `static/fonts/` klasöründen gelir (DejaVu Sans, serbest lisans). Sistem fontu kullanılmaz.
- `style.css` içinde `* { animation: none !important; transition: none !important; caret-color: transparent; }`.
- Sayfa hazır olunca çekilir: `WebDriverWait` ile `.alt-bilgi` öğesi beklenir, ardından `document.fonts.ready` ve tüm görsellerin yüklendiği kontrol edilir. `time.sleep` kullanılmaz.
- Tarayıcı `SELENIUM_URL` tanımlıysa `webdriver.Remote` ile Docker’daki Selenium’a, değilse yerel headless Chrome’a bağlanır. Mağaza adresi `MAGAZA_URL` değişkeninden okunur (Docker’da `http://magaza:5000`, yerelde `http://localhost:5000`).

**`yakala.py` fonksiyonları**

- `surucu_ac()`: ayarlara göre sürücüyü açar ve pencere boyutunu sabitler.
- `ekran_al(surucu, sayfa, bozulma=None)`: adresi kurar, sayfanın hazır olmasını bekler, PNG baytlarını döndürür.
- `gurultu_kontrolu(surucu)`: her sayfayı 3 kez çeker ve en büyük piksel farkını döndürür. Beklenen değer 0’dır, 0’dan büyükse veri toplama durur ve hata mesajı basılır.
- `veri_topla()`: önce gürültü kontrolünü çalıştırır, sonra 4 temiz ve 64 bozuk görüntüyü `veri/goruntuler/<sayfa>__<bozulma>.png` adıyla kaydeder.

Komut satırından `python -m arac.yakala` veri toplamayı başlatır. Gürültü kontrolünün sonucu `sonuclar/gurultu.json` dosyasına yazılır ve rapordaki tekrarlanabilirlik kanıtı olur.

Temiz ve bozuk görüntüler aynı ortamda ve aynı çalıştırmada alınır. Docker ile yerel çalıştırma arasında birkaç piksel fark olabilir, bu yüzden iki ortamın görüntüleri hiçbir zaman karıştırılmaz.

## Dört yöntem

Her yöntem `yontemler.py` içinde iki görüntü alan ve tek bir sayı döndüren bir fonksiyondur. Sayı ne kadar büyükse fark o kadar büyüktür; 0 fark yok demektir. Hata mı kozmetik mi kararı bu fonksiyonlarda değil, değerlendirmede seçilen eşikle verilir.

| Fonksiyon | Skor | Kütüphane |
| --- | --- | --- |
| `piksel_farki(a, b)` | Değişen piksel oranı: en az bir renk kanalı farklı olan piksel sayısı / toplam piksel | NumPy |
| `ssim_farki(a, b)` | 1 − SSIM, gri tonlamalı tam sayfada (`data_range=255`) | scikit-image |
| `clip_mesafesi(a, b)` | 1 − kosinüs benzerliği, CLIP ViT-B/32 görüntü embedding’leri (`openai/clip-vit-base-patch32`) | transformers, torch (CPU) |
| `dino_mesafesi(a, b)` | 1 − kosinüs benzerliği, DINOv2 small CLS embedding’leri (`facebook/dinov2-small`) | transformers, torch (CPU) |

**Embedding’lerde değişen bölge.** 1280 × 1000’lik bir sayfa modele 224 × 224 olarak girer; bu küçültmede kaybolan bir buton neredeyse görünmez olur. Bu yüzden `degisen_bolge(a, b)` iki görüntünün farklı olduğu bölgeyi bulur: farklı piksellerin sınır kutusu, 16 piksel pay ile ve en az 224 × 224 olacak şekilde. CLIP ve DINOv2 iki görüntünün bu aynı kesitini karşılaştırır. Hiç fark yoksa skor doğrudan 0 olur.

Böylece 1 piksellik kayma gibi her yere yayılan bir fark tüm sayfayı kapsar ve embedding’i pek değiştirmez. Kaybolan bir buton ise küçük bir kesitin anlamını tamamen değiştirir. Bu tercih raporda yöntem bölümünde açıklanır ve geçerliliğe tehditler bölümünde de anılır: embedding yöntemleri bölgeyi bulmak için piksel farkına dayanır.

**Ek analiz.** Kesit tercihinin etkisini göstermek için CLIP ve DINOv2 bir kez de tam sayfa üzerinde çalıştırılır (`kesit=False`). Sonuç tablosunda bu ikisi “CLIP (tam sayfa)” ve “DINOv2 (tam sayfa)” satırları olarak yer alır.

**Diğer fonksiyonlar**

- `fark_kutulari(a, b)`: OpenCV ile fark maskesini çıkarır, genişletir (`dilate`), dış konturları bulur ve 20 pikselden küçük kutuları atar. Kutuları kırmızı çerçeveyle bozuk görüntünün üzerine çizer. Yalnızca sonuç sayfasında gösterim içindir, skora katılmaz.
- Modeller `functools.lru_cache` ile bir kez yüklenir ve `torch.no_grad()` altında CPU’da çalışır. 64 örneğin tümü birkaç dakikada hesaplanır.
- `HF_HUB_OFFLINE=1` ile modeller yalnızca imajın içindeki önbellekten okunur, çalışırken internete çıkılmaz.

## Değerlendirme protokolü

Tüm yöntemler aynı 64 örnek, aynı bölme ve aynı eşik seçme kuralıyla ölçülür; adil karşılaştırma bu üç şarta dayanır. Hepsi `degerlendir.py` içindedir ve `python -m arac.degerlendir` ile çalışır.

1. **Skorlar:** `etiketler.csv` içindeki her satır için temiz ve bozuk görüntü yüklenir, 6 skor hesaplanır (4 yöntem ve 2 tam sayfa embedding). Sonuç `sonuclar/skorlar.csv` dosyasına yazılır.
2. **Bölme:** Örnekler etikete göre tabakalı olarak ikiye bölünür: 32 kalibrasyon, 32 test (`train_test_split`, `stratify`, `random_state=42`).
3. **Eşik:** Kural “skor > eşik ise hata”dır. Aday eşikler kalibrasyon skorlarının ardışık ortalamalarıdır. Kalibrasyon F1’ini en yüksek yapan seçilir; eşitlikte büyük eşik alınır, çünkü daha az yanlış alarm verir. Eşikler `sonuclar/esikler.json` dosyasına yazılır.
4. **Test:** Eşikler test yarısına uygulanır; precision, recall, F1, doğruluk ve karışıklık matrisi hesaplanır (scikit-learn). Sonuç `sonuclar/metrikler.json` dosyasına yazılır.
5. **Naif satır:** Hiçbir şey öğrenmeden “piksel farkı > 0 ise hata” diyen klasik araç da tabloya eklenir. Recall’u 1, precision’ı yaklaşık 0,5 çıkar ve yanlış alarm sorununu tek satırda gösterir.
6. **Sağlamlık:** Bölme 0–9 tohumlarıyla 10 kez tekrarlanır. Her yöntem için F1’in ortalaması ve standart sapması raporlanır. Tek bir şanslı bölmeye güvenilmediği böyle gösterilir.
7. **Bozulma bazında analiz:** Tohum 42 eşikleri 64 örneğin tümüne uygulanır ve her yöntemin hangi bozulmada yanıldığı bir tabloya yazılır. Sunumdaki “CLIP bu hatayı neden kaçırdı?” sorusu bu tabloyla cevaplanır.

**Üretilen dosyalar** (`sonuclar/`)

| Dosya | İçerik |
| --- | --- |
| `skorlar.csv` | 64 satır × 6 skor ve etiket |
| `esikler.json` | Tohum 42 ile seçilen eşikler, canlı demo da bunları kullanır |
| `metrikler.json` | Test yarısında P/R/F1, doğruluk, karışıklık matrisi ve 10 tohum özeti |
| `ozet.md` | Rapora kopyalanacak Markdown tabloları: ana tablo, 10 tohum tablosu, bozulma bazında tablo |
| `ortam.json` | Python, NumPy, scikit-image, OpenCV, torch, transformers, Selenium ve Chrome sürümleri, model adları, tohum, tarih |
| `gurultu.json` | Gürültü kontrolünün sonucu |
| `f1_karsilastirma.png` | Yöntem başına test F1 çubukları, 10 tohumun standart sapması hata çubuğu olarak |
| `skor_dagilimi.png` | Her yöntem için bir panel: hata ve kozmetik örneklerin skorları nokta olarak, seçilen eşik yatay çizgi olarak. Ayırma gücü burada gözüyle görülür |
| `karisiklik_matrisleri.png` | Her yöntem için 2 × 2 karışıklık matrisi, tek bir ızgarada |

Grafikler matplotlib ile (`Agg`) çizilir. Eksen ve başlıklar Türkçedir, hata ve kozmetik her grafikte aynı iki renkle gösterilir.

## Sonuç sayfası ve canlı demo

Demo tek bir sayfadan yürür: `http://localhost:8000`. Sayfanın üst yarısı canlı karşılaştırma, alt yarısı önceden hesaplanmış toplu sonuçlardır. Canlı kısım çalışmazsa alt yarı tek başına sunuma yeter.

**Üst yarı: canlı karşılaştırma**

- İki açılır liste (sayfa ve bozulma) ve bir “Karşılaştır” butonu. Liste seçenekleri `etiketler.csv` dosyasından okunur.
- Butona basılınca `POST /karsilastir` çalışır: Selenium temiz ve bozuk sayfayı o anda çeker, dört yöntem skorları hesaplar, `esikler.json` ile karar verir.
- Yan yana üç görüntü: temiz, bozuk ve fark kutulu bozuk. Görüntüler `sonuclar/canli/` altına yazılır ve sayfada gösterilir.
- Altında tablo: yöntem, skor, eşik, karar (HATA veya KOZMETİK), doğru cevap ve doğru mu yanlış mı işareti.
- Selenium’a ulaşılamazsa sayfa çökmez, kısa bir uyarı gösterir ve alt yarı yine çalışır.

**Alt yarı: toplu sonuçlar** (`sonuclar/` dosyalarından okunur, yeniden hesaplanmaz)

- Ana tablo: yöntem, precision, recall, F1, doğruluk, 10 tohum F1 ortalaması ± standart sapma. Naif satır ve iki tam sayfa satırı dahil.
- Üç grafik: F1 karşılaştırması, skor dağılımı, karışıklık matrisleri.
- Bozulma bazında tablo: hangi yöntem hangi bozulmada yanıldı.
- Alt bilgide gürültü kontrolü sonucu ve `ortam.json` özeti (sürümler, tohum).

**Canlı demo akışı (yaklaşık 3 dakika)**

1. `docker compose up -d` ile üç servis açılır. Bu adım sunumdan önce yapılır.
2. Mağaza gösterilir: `localhost:5000/urun/1`, ardından aynı sayfa `?bozulma=buton_yok` ve `?bozulma=renk_tonu` ile.
3. Sonuç sayfasında önce ürün detayı + `renk_tonu` karşılaştırılır. İsteğe bağlı olarak `localhost:7900` sekmesinde Selenium’un sayfayı açması izlenir. Beklenen sonuç: piksel farkı HATA der (yanlış alarm), embedding yöntemleri KOZMETİK der.
4. Ardından aynı sayfa + `buton_yok`: dört yöntem de HATA der.
5. Alt yarıya inilir: tablo ve grafiklerle “64 örnekte genel tablo böyle” denir.

Beklenen sonuçlar bir hipotezdir. Gerçek ölçüm başka çıkarsa demo için ölçümde net ayrılan iki örnek seçilir ve README’deki demo adımları güncellenir. Sonuçlar hipoteze uyacak diye değiştirilmez.

## Docker ve tekrarlanabilirlik

`docker compose up -d --build` üç servisi kaldırır ve demo için başka bir kurulum gerekmez. Model ağırlıkları imaj kurulurken indirilir; imaj bir kez kurulduktan sonra internet gerekmez.

| Servis | İmaj | Port | Görevi |
| --- | --- | --- | --- |
| `magaza` | `magaza/Dockerfile` (python:3.12-slim + Flask) | 5000 | Demo mağaza |
| `selenium` | `selenium/standalone-chrome:4.55.0-20261212` (sabit etiket) | 4444, 7900 | Tarayıcı; 7900’de şifresiz izleme (`SE_VNC_NO_PASSWORD=true`), `shm_size: 2g` |
| `arac` | `arac/Dockerfile` (python:3.12-slim + torch CPU + modeller) | 8000 | Yakalama, değerlendirme, sonuç sayfası |

```yaml
services:
  magaza:
    build: { context: ., dockerfile: magaza/Dockerfile }
    ports: ["5000:5000"]
  selenium:
    image: selenium/standalone-chrome:4.55.0-20261212
    shm_size: 2g
    ports: ["4444:4444", "7900:7900"]
    environment:
      SE_VNC_NO_PASSWORD: "true"
      # Pencere 1280x1000 görünen alan + araç çubuğu ekrana sığsın diye
      SE_SCREEN_WIDTH: "1920"
      SE_SCREEN_HEIGHT: "1200"
  arac:
    build: { context: ., dockerfile: arac/Dockerfile }
    ports: ["8000:8000"]
    environment:
      SELENIUM_URL: http://selenium:4444
      MAGAZA_URL: http://magaza:5000
    volumes: ["./veri:/app/veri", "./sonuclar:/app/sonuclar"]
    depends_on: [magaza, selenium]
```

**`arac/Dockerfile` adımları**

1. `pip install torch --index-url https://download.pytorch.org/whl/cpu` (CUDA’lı büyük paketi indirmemek için).
2. `pip install -r requirements-arac.txt` (transformers, scikit-image, opencv-python-headless, scikit-learn, matplotlib, selenium, flask, pytest, pillow, numpy).
3. `python -m arac.modelleri_indir`: CLIP ve DINOv2 ağırlıklarını imaj içindeki Hugging Face önbelleğine indirir.
4. `ENV HF_HUB_OFFLINE=1`, ardından varsayılan komut sonuç sayfasını başlatır.

**Komutlar** (README’de de aynısı yazılır)

| Amaç | Komut |
| --- | --- |
| Her şeyi başlat | `docker compose up -d --build` |
| Veriyi yeniden topla | `docker compose exec arac python -m arac.yakala` |
| Sonuçları yeniden hesapla | `docker compose exec arac python -m arac.degerlendir` |
| Testleri çalıştır | `docker compose exec arac pytest` |
| Docker’sız yerel çalıştırma | `pip install -r requirements-arac.txt`, mağazayı `flask --app magaza/app run` ile aç, aynı `python -m arac...` komutları (yerel headless Chrome) |

**Tekrarlanabilirlik için raporlananlar:** sabit sürümler (`requirements-*.txt` içinde `==` ile, kurulumdan sonra `pip freeze` ile doğrulanır), sabit Selenium imaj etiketi, model adları, tohum 42 ve 0–9, pencere boyutu, gürültü kontrolü sonucu ve `ortam.json`. Ham görüntüler ve skorlar repoda olduğu için rapordaki her sayı yeniden üretilebilir.

Selenium imaj etiketi, 19 Aralık 2026 itibarıyla docker-selenium README’sinde gösterilen sürümdür. Kodlama sırasında daha yenisi varsa o seçilip sabitlenebilir.

## Testler ve görsel doğrulama

Araç bitti sayılmadan önce otomatik testler geçmeli ve sayfaların ekran görüntüsü alınıp gözle kontrol edilmelidir. Testler pytest ile yazılır; Selenium isteyen testler `@pytest.mark.selenium` ile işaretlenir ve Selenium yoksa atlanır.

| Dosya | Ne test eder |
| --- | --- |
| `test_magaza.py` | 4 sayfa 200 döner; 16 bozulmanın her biri `<body>` sınıfını ekler; bilinmeyen bozulma 400 döner; `etiketler.csv` 64 satırdır, 32 hata ve 32 kozmetik içerir ve her bozulma mağazada tanımlıdır |
| `test_yontemler.py` | Aynı iki görüntüde dört skor 0’dır; küçük bir kare boyandığında piksel ve SSIM skorları 0’dan büyüktür; `degisen_bolge` boyanan kareyi kapsar ve en az 224 × 224’tür; `fark_kutulari` en az bir kutu çizer. CLIP ve DINOv2 testleri modeller yüklü değilse atlanır |
| `test_degerlendir.py` | Elle hazırlanmış küçük bir veriyle: eşik seçimi mükemmel ayrılan veride F1 = 1 verir; eşitlikte büyük eşik seçilir; bölme 32/32 ve tabakalıdır; aynı tohum aynı bölmeyi verir. Sonuç sayfası Flask test istemcisiyle 200 döner ve tabloyu içerir |
| `test_gurultu.py` | Selenium ile her sayfanın 3 çekimi birebir aynıdır |

**Görsel doğrulama** (Claude Code yapar, kodun parçası değildir)

Ekran görüntüleri webapp-testing skill’i (Playwright) ile alınır ve tek tek açılıp bakılır. Bu betikler ve çıktıları repoya eklenmez.

- [ ] 4 temiz sayfa: düzen bozuk değil, yazılar Türkçe karakterlerle doğru, görseller yüklü, sayfa 1280 × 1000 alana sığıyor, kaydırma çubuğu yok.
- [ ] 64 bozuk görüntüden oluşan bir temas sayfası (ızgara): her hata bozulması gözle açıkça görülüyor, her kozmetik bozulma temiz sayfadan ayırt edilebiliyor ama işlevi bozmuyor, hiçbir bozulma etkisiz kalmıyor.
- [ ] Sonuç sayfası, canlı karşılaştırma yapılmış hâliyle: üç görüntü yan yana, fark kutuları doğru yerde, tablo okunaklı.
- [ ] Sonuç sayfasının alt yarısı: üç grafik yüklü, eksen yazıları okunuyor, tablolar taşmıyor.
- [ ] Docker çalışıyorsa aynı kontroller `docker compose` ile kalkan servislerde tekrarlanır.

**Bitti kriterleri**

- [ ] `pytest` hatasız geçer (Selenium testleri dahil, Selenium’un olduğu ortamda).
- [ ] Gürültü kontrolü 0 fark verir ve `gurultu.json` yazılmıştır.
- [ ] `veri/goruntuler/` içinde 68 PNG, `sonuclar/` içinde tablodaki tüm dosyalar vardır.
- [ ] Yukarıdaki görsel kontrollerin hepsi yapılmış, bulunan sorunlar düzeltilmiştir.
- [ ] README’deki komutlar sırayla çalıştırılmış ve çalışmıştır.
- [ ] Docker kullanılamıyorsa bu durum, `docker compose config` sonucu ve kullanıcının kendi bilgisayarında yapması gereken kontrol son mesajda açıkça yazılır.

## Kod, arayüz ve git kuralları

Kod, her kişinin kendi dosyasını sunumda satır satır anlatabileceği kadar sade olur. Ölçüt okunabilirliktir; sınıf yasağı yoktur, ama sınıf yalnızca gerçekten işe yaradığı yerde kullanılır.

**Kod**

- Yalnızca isteneni yapar. Soyut temel sınıf, eklenti sistemi, yapılandırma katmanı ya da “ileride lazım olur” diye eklenen seçenek yoktur.
- Düz fonksiyonlar tercih edilir. Fonksiyon adları Türkçe ve ne yaptığını söyler: `ekran_al`, `piksel_farki`, `esik_sec`.
- Yorumlar az, kısa ve Türkçedir. Yalnızca koddan anlaşılmayan “neden”i açıklar. Her dosyanın başında dosyanın ne yaptığını söyleyen tek satırlık bir açıklama olur.
- Her fonksiyon kısadır, bir dosya 150 satırı geçmez.
- Ruff ile biçimlendirilir ve lint temizdir (yerelde çalıştırılır, CI yok).

**Arayüz: unslop**

[unslop](https://github.com/heydamir/unslop), yapay zekâ üretimi gibi duran arayüzleri (mor gradyanlar, parlamalar, emoji etiketler, bağıran metinler, düzensiz boşluklar) tasarlanmış bir arayüze çeviren bir Claude Code eklentisidir. Kod stilini değil, **ekranı** düzeltir. Bu yüzden iki yerde kullanılır:

1. **Mağaza:** Mağaza bittikten sonra ve **ilk temiz görüntüler alınmadan önce**. Mağazanın görünümü veri toplandıktan sonra değişirse tüm veri geçersiz olur. unslop’tan sonra mağaza CSS’i dondurulur.
2. **Sonuç sayfası:** Sayfa bittikten sonra.

Kurulum: `claude plugin install unslop --marketplace heydamir/unslop` (eski sürümde: `claude plugin marketplace add heydamir/unslop` ve `claude plugin install unslop@heydamir`), ardından yeni oturum veya `/reload-plugins`. unslop düzenlemeden önce bir yön önerir; tek promptla çalışırken onay beklenmez, yön prompta yazılıdır: sade, sıcak, küçük bir mahalle kitapçısı; krem arka plan, koyu yeşil vurgu, DejaVu Sans, emoji ve gradyan yok. Sonuç sayfası için: sade bir laboratuvar raporu görünümü, beyaz zemin, iki sabit renk (hata ve kozmetik).

**Git**

- **Kesin kural:** Commit’lerde ve PR’larda Claude veya başka bir yapay zekâ asla ortak yazar olarak yazılmaz. `Co-Authored-By: Claude`, `Claude-Session` satırı ya da “Generated with Claude Code” notu eklenmez.
- Commit mesajları tamamen Türkçedir, İngilizce kelime veya `feat:` gibi önek içermez. Kısa ve basit bir cümledir: `Mağaza sayfaları eklendi`, `SSIM farkı hesaplanıyor`, `Eşik seçimi için testler yazıldı`.
- Her commit yalnızca bir kişinin dosyalarına dokunur (dosya sahipleri akış bölümündeki ağaçtadır). Ortak dosyalar (`docker-compose.yml`, `README.md`) ayrı commit’lerde gelir. Böylece geçmiş kişilere göre okunabilir.
- Küçük ve sık commit, tek büyük commit’ten iyidir. Ana dal `main`’dir.

## İş bölümü

Kodu Claude Code yazar; iş yine de dosya bazında üç kişiye bölünür. Her kişi kendi dosyalarını okuyup anlar, sunumda o kısmı anlatır ve sorulara cevap verir; yönergedeki “çalışma sahipliği” puanı buradan gelir.

|  | Kişi 1: Mağaza ve veri | Kişi 2: Yakalama ve yöntemler | Kişi 3: Değerlendirme ve sonuçlar |
| --- | --- | --- | --- |
| Kod | `magaza/` (rotalar, şablonlar, CSS, bozulmalar), `magaza/Dockerfile` | `arac/ayarlar.py`, `yakala.py`, `yontemler.py`, `modelleri_indir.py`, `arac/Dockerfile` | `arac/degerlendir.py`, `raporla.py`, `sonuc_sayfasi.py`, `templates/sonuc.html` |
| Veri ve çıktı | `veri/etiketler.csv`, `docs/etiket_kurallari.md` | `veri/goruntuler/`, `sonuclar/gurultu.json` | `sonuclar/` içindeki tablolar ve grafikler |
| Test | `test_magaza.py` | `test_yontemler.py`, `test_gurultu.py` | `test_degerlendir.py` |
| Ortak | `docker-compose.yml` | README kurulum bölümü | README demo bölümü |
| Rapor bölümleri | Problem ve araştırma sorusu, ilgili çalışmalar, veri ve etiketleme | Yöntem ve deney düzeneği, tekrarlanabilirlik | Metrikler, bulgular, geçerliliğe tehditler, sonuç |
| Sunumda anlattığı | Problem, mağaza, bozulmalar, etiket kuralları | Selenium, gürültü kontrolü, dört yöntem | Canlı demo, sonuç tablosu ve grafikler |

Etiketleme üç kişinin ortak işidir: her biri 64 örneği bağımsız etiketler, uyuşma oranı rapora girer. Özet, AI kullanım beyanı ve kaynakça birlikte yazılır.

## Rapor taslağı

Rapor 5–10 sayfa olur ve yönergedeki yapıyı izler. Rapor bu tek promptun işi değildir; kod, raporun ihtiyaç duyduğu tüm sayıları ve grafikleri `sonuclar/` klasörüne hazır bırakır (`ozet.md` tabloları doğrudan kopyalanır).

1. **Özet:** soru, yöntem, 64 örnek, ana sonuç tek cümlede (en iyi F1 ve naif aracın precision’ı).
2. **Problem ve araştırma sorusu:** yanlış alarm sorunu, soru ve hipotez.
3. **İlgili çalışmalar:** görsel GUI testi, görüntü benzerliği ölçütleri (SSIM, öğrenilmiş benzerlik), görsel embedding modelleri.
4. **Yöntem ve deney düzeneği:** mağaza, yakalama ayarları, dört yöntem, değişen bölge tercihi, Docker ortamı.
5. **Veriler ve metrikler:** bozulma kataloğu, etiket kuralları, etiketleyiciler arası uyuşma, bölme, eşik kuralı, P/R/F1.
6. **Bulgular:** ana tablo, 10 tohum tablosu, üç grafik, bozulma bazında hatalar, tam sayfa ve kesit karşılaştırması.
7. **Geçerliliğe tehditler:** yapay bozulmalar gerçek hataları tam temsil etmez; tek mağaza ve tek tarayıcı; 64 örnek küçüktür; etiketleri araştırmacıların kendisi koyar; embedding yöntemleri bölge için piksel farkına dayanır; canlı demo eşikleri veri toplandığı ortamdan gelir.
8. **Sonuç ve gelecek çalışmalar.**
9. **Kaynakça** (en az 5, en az 3’ü son beş yıldan).
10. **Ekler:** kurulum adımları, sürümler (`ortam.json`), **yapay zekâ kullanım beyanı**: kodun Claude Code ile yazıldığı, kullanılan model, verilen prompt (bu dokümandaki prompt), insan tarafından yapılan düzeltmeler, tüm sayıların ekip tarafından yeniden çalıştırılarak doğrulandığı ve sınırlılıklar. CLIP ve DINOv2 de yapay zekâ modeli olarak burada anılır.

**Aday kaynaklar.** Bunlar bilinen çalışmalardır, ancak rapora girmeden önce her birinin künyesi orijinal kaynağından doğrulanmalıdır.

| Kaynak | Yıl | Neden |
| --- | --- | --- |
| Wang, Bovik, Sheikh, Simoncelli. Image quality assessment: from error visibility to structural similarity. IEEE Transactions on Image Processing | 2004 | SSIM’in kaynağı |
| Radford ve ark. Learning Transferable Visual Models From Natural Language Supervision. ICML | 2021 | CLIP |
| Oquab ve ark. DINOv2: Learning Robust Visual Features without Supervision. TMLR | 2024 | DINOv2 |
| Caron ve ark. Emerging Properties in Self-Supervised Vision Transformers. ICCV | 2021 | DINO, DINOv2’nin temeli |
| Dosovitskiy ve ark. An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. ICLR | 2021 | ViT mimarisi |
| Zhang ve ark. The Unreasonable Effectiveness of Deep Features as a Perceptual Metric. CVPR | 2018 | Derin özelliklerle görsel benzerlik |
| Mahajan, Halfond. Detection and Localization of HTML Presentation Failures Using Computer Vision-Based Techniques. ICST | 2015 | Web sayfalarında görsel hata tespiti |
| Alégroth, Feldt, Ryrholm. Visual GUI testing in practice: challenges, problems and limitations. Empirical Software Engineering | 2015 | Görsel GUI testinin pratikteki sorunları |
| Moran ve ark. Automated Reporting of GUI Design Violations for Mobile Apps. ICSE | 2018 | Tasarımdan sapmaların otomatik tespiti |

Son beş yıl şartını Radford (2021), Caron (2021), Dosovitskiy (2021) ve Oquab (2024) karşılar.

## Başlamadan önce: kurulum

Kodlama kullanıcının kendi bilgisayarında Claude Code ile yapılır. Aşağıdaki adımlar prompt verilmeden önce bir kez yapılır.

1. **Skill’ler** (Claude Code içinde):
   - unslop: `/plugin marketplace add heydamir/unslop`, ardından `/plugin install unslop@heydamir`
   - webapp-testing: `/plugin marketplace add anthropics/skills`, ardından `/plugin install example-skills@anthropic-agent-skills` (webapp-testing bu paketin içindedir)
   - Sonra `/reload-plugins` ya da yeni bir oturum.
2. **webapp-testing için Playwright:** `pip install playwright` ve `playwright install chromium`. webapp-testing yalnızca Claude Code’un kendi görsel kontrolü içindir: sayfaların ekran görüntüsünü alıp bakar. Projenin kendisi Selenium kullanır; Playwright `requirements` dosyalarına ve repoya girmez.
3. **Ortak yazar satırını kapat:** `~/.claude/settings.json` içine `"attribution": {"commit": "", "pr": "", "sessionUrl": false}` eklenir. Eski `includeCoAuthoredBy` ayarı artık kullanılmıyor; yeni sürümlerde kısaca `"attribution": false` da olur.
4. **CLAUDE.md:** Repo köküne aşağıdaki dosya konur. Claude Code her oturumda bunu okur.
5. **Docker Desktop** açık, **Python 3.12** kurulu olmalıdır.
6. **İsteğe bağlı kontroller:** Her kişinin kısmı bitince `/simplify` (gereksiz karmaşıklığı temizler), teslimden önce `/code-review` (hata arar).

```markdown
# Proje kuralları

- Commit ve PR'lara asla Co-Authored-By: Claude, Claude-Session ya da "Generated with Claude Code" ekleme.
- Commit mesajları tamamen Türkçe, kısa ve basit cümleler. İngilizce kelime veya feat: gibi önek yok.
- Her commit yalnızca tek bir kişinin dosyalarına dokunur (Kişi 1: magaza/, veri/etiketler.csv, docs/; Kişi 2: arac/ayarlar.py, yakala.py, yontemler.py, modelleri_indir.py, arac/Dockerfile, veri/goruntuler/; Kişi 3: arac/degerlendir.py, raporla.py, sonuc_sayfasi.py, templates/, sonuclar/).
- Kod basit ve okunur, yalnızca isteneni yapar. Gereksiz sınıf ve soyutlama yok.
- Yorumlar az, kısa, Türkçe. Dosya başında tek satırlık açıklama.
- Arayüz değişikliklerinde unslop skill'ini kullan. Mağaza CSS'i veri toplandıktan sonra değişmez.
- Görsel kontrol için webapp-testing skill'ini kullan; proje kodu Selenium kullanır.
- Sonuçlar hipoteze uydurulmaz.
```

## Claude Code için tek prompt

Bu dokümanın Markdown hâli boş bir repoda Claude Code’a olduğu gibi yapıştırılır; aşağıdaki metin o mesajın son parçasıdır. Adımlar sıralıdır ve her adımın sonunda bir kontrol vardır; kontrol geçmeden sonraki adıma geçilmez.

**Ağ:** İmaj kurulurken `huggingface.co` (model ağırlıkları) ve `download.pytorch.org` (CPU torch) adreslerine erişim gerekir. Kurumsal bir ağ bu adresleri engelliyorsa CLIP ve DINOv2 indirilemez.

```markdown
Bu repoda BLM7037 dersi için "Yapay Zekâ ile Görsel Regresyon Testi" projesini baştan sona kur.
Uygulama planı bu mesajın tamamıdır; yukarıdaki her bölüme uy. Planı docs/PLAN.md olarak repoya da kaydet.
Bana soru sormadan sonuna kadar ilerle; yalnızca bir adım gerçekten takılırsa dur.

Kesin kurallar: CLAUDE.md dosyasındaki kurallar geçerlidir. CLAUDE.md yoksa "Başlamadan önce" bölümündeki içerikle oluştur.

Adımlar:
0. Ortam: Python 3.12 ve Docker çalışıyor mu, unslop ve webapp-testing skill'leri yüklü mü kontrol et.
   Eksik varsa bana tek mesajda söyle ve dur.
1. Mağaza (Kişi 1): 4 sayfa, 16 bozulma, gömülü DejaVu Sans fontu, etiketler.csv, etiket_kurallari.md, test_magaza.py.
   Kontrol: testler geçer; webapp-testing ile 4 temiz sayfanın ekran görüntüsünü al ve bak.
2. unslop ile mağazayı düzelt. Yön: sade, sıcak bir mahalle kitapçısı, krem zemin, koyu yeşil vurgu, emoji ve gradyan yok. Onay bekleme.
   Kontrol: sayfalara tekrar bak; ardından mağaza CSS'ini dondur.
3. Yakalama (Kişi 2): ayarlar.py, yakala.py, test_gurultu.py.
   Kontrol: gürültü kontrolü 0 fark verir.
4. Veri toplama: 4 temiz + 64 bozuk görüntü.
   Kontrol: 64 görüntüden tek seferlik bir temas sayfası yap ve bak. Her hata açıkça görünmeli, her kozmetik fark seçilebilmeli ama işlevi bozmamalı, hiçbir bozulma etkisiz kalmamalı. Sorun varsa CSS değerini düzelt, etiketleri plandaki tabloyla tutarlı tut, veriyi yeniden topla.
5. Yöntemler (Kişi 2): yontemler.py, modelleri_indir.py, test_yontemler.py.
   Kontrol: testler geçer.
6. Değerlendirme (Kişi 3): degerlendir.py, test_degerlendir.py; sonuclar/ içindeki tüm dosyalar.
   Kontrol: testler geçer; üç grafiği açıp bak.
7. Sonuç sayfası (Kişi 3): sonuc_sayfasi.py ve sonuc.html; ardından unslop (sade laboratuvar raporu görünümü).
   Kontrol: canlı karşılaştırmayı ürün detayı + renk_tonu ve buton_yok için çalıştır; webapp-testing ile sayfanın ekran görüntüsünü al ve bak.
8. Docker: iki Dockerfile ve docker-compose.yml. docker compose up -d --build ile her şeyi kaldır; pytest'i ve 7. adımın kontrolünü konteynerlerde tekrarla.
9. README: kurulum, komutlar, demo adımları, sonuç tablosu (ozet.md'den). Komutları README'deki sırayla bir kez daha çalıştır.
10. Ruff ile biçimlendir, lint temiz olsun. /simplify ile her kişinin dosyalarını gözden geçir. Commit'leri kişilere göre grupla.

Sonda bana şunları yaz: ana sonuç tablosu, demo için önerdiğin iki örnek, geçmeyen ya da atlanan her şey ve benim yapmam gereken kontroller.
```

Prompt adımları planın bölümleriyle birebir eşleşir. Bir ayrıntı değişecekse önce bu doküman güncellenir, prompt aynı kalır.

**Açık konular**

- Sunum tarihi (24 veya 31 Aralık) henüz belli değil. Planı etkilemez, yalnızca teslim tarihini belirler.
- Selenium imaj etiketi kodlama günü güncel sürümle değiştirilebilir.
