"""Selenium ile mağaza sayfalarının ekran görüntüsünü alır, gürültüyü kontrol eder ve veriyi toplar."""

import csv
import io
import json
from datetime import datetime

import numpy as np
from PIL import Image
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from arac import ayarlar

# Fontlar ve tüm görseller (kırık olanlar dahil) yüklenince true döner.
HAZIR_JS = """
const bitti = arguments[arguments.length - 1];
document.fonts.ready.then(() => bitti(Array.from(document.images).every(g => g.complete)));
"""


def gorunen_alan(surucu):
    """Görünen alanın (genişlik, yükseklik) değeri; yerel headless Chrome bunu ancak sayfa yüklenince günceller."""
    surucu.get("data:text/html,")
    return tuple(surucu.execute_script("return [window.innerWidth, window.innerHeight]"))


def surucu_ac():
    """Docker'daki Selenium'a ya da yerel headless Chrome'a bağlanır, görünen alanı 1280x1000 yapar."""
    secenekler = webdriver.ChromeOptions()
    secenekler.add_argument("--force-device-scale-factor=1")
    secenekler.add_argument("--hide-scrollbars")
    if ayarlar.SELENIUM_URL:
        surucu = webdriver.Remote(command_executor=ayarlar.SELENIUM_URL, options=secenekler)
    else:
        secenekler.add_argument("--headless=new")
        surucu = webdriver.Chrome(options=secenekler)
    surucu.set_script_timeout(ayarlar.BEKLEME_SURESI)

    # Pencerenin araç çubuğu ve çerçevesi görünen alanı küçültür; farkı ölçüp pencereyi büyütüyoruz.
    hedef = (ayarlar.PENCERE_GENISLIK, ayarlar.PENCERE_YUKSEKLIK)
    surucu.set_window_size(*hedef)
    genislik, yukseklik = gorunen_alan(surucu)
    surucu.set_window_size(2 * hedef[0] - genislik, 2 * hedef[1] - yukseklik)
    gorunen = gorunen_alan(surucu)
    if gorunen != hedef:
        surucu.quit()
        raise RuntimeError(f"Görünen alan {gorunen} oldu, {hedef} olmalıydı.")
    return surucu


def ekran_al(surucu, sayfa, bozulma=None):
    """Sayfayı (isteğe bağlı bozulmayla) açar, hazır olmasını bekler ve PNG baytlarını döndürür."""
    adres = ayarlar.MAGAZA_URL + ayarlar.SAYFALAR[sayfa]
    if bozulma:
        adres += "?bozulma=" + bozulma
    surucu.get(adres)
    bekle = WebDriverWait(surucu, ayarlar.BEKLEME_SURESI)
    bekle.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".alt-bilgi")))
    bekle.until(lambda s: s.execute_async_script(HAZIR_JS))
    return surucu.get_screenshot_as_png()


def png_dizisi(png):
    """PNG baytlarını RGB NumPy dizisine çevirir."""
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=np.int16)


def gurultu_kontrolu(surucu):
    """Her sayfayı 3 kez çeker ve çekimler arasındaki en büyük piksel farkını (0-255) döndürür."""
    en_buyuk = 0
    for sayfa in ayarlar.SAYFALAR:
        cekimler = [png_dizisi(ekran_al(surucu, sayfa)) for _ in range(3)]
        for cekim in cekimler[1:]:
            en_buyuk = max(en_buyuk, int(np.abs(cekim - cekimler[0]).max()))
    return en_buyuk


def ornekleri_oku():
    """etiketler.csv içindeki (sayfa, bozulma) çiftlerini döndürür."""
    with open(ayarlar.ETIKETLER, encoding="utf-8") as f:
        return [(satir["sayfa"], satir["bozulma"]) for satir in csv.DictReader(f)]


def veri_topla():
    """Gürültü kontrolünden sonra 4 temiz ve 64 bozuk görüntüyü kaydeder."""
    ayarlar.GORUNTU_KLASORU.mkdir(parents=True, exist_ok=True)
    ayarlar.SONUC_KLASORU.mkdir(parents=True, exist_ok=True)
    surucu = surucu_ac()
    try:
        fark = gurultu_kontrolu(surucu)
        sonuc = {
            "en_buyuk_piksel_farki": fark,
            "cekim_sayisi": 3,
            "sayfalar": list(ayarlar.SAYFALAR),
            "pencere": [ayarlar.PENCERE_GENISLIK, ayarlar.PENCERE_YUKSEKLIK],
            "tarayici": surucu.capabilities.get("browserVersion"),
            "tarih": datetime.now().isoformat(timespec="seconds"),
        }
        (ayarlar.SONUC_KLASORU / "gurultu.json").write_text(json.dumps(sonuc, indent=2), encoding="utf-8")
        if fark > 0:
            raise SystemExit(f"Gürültü kontrolü başarısız: aynı sayfanın çekimleri {fark} kadar farklı.")
        print("Gürültü kontrolü geçti: 3 çekim birebir aynı.")

        for sayfa in ayarlar.SAYFALAR:
            (ayarlar.GORUNTU_KLASORU / f"{sayfa}__temiz.png").write_bytes(ekran_al(surucu, sayfa))
        for sayfa, bozulma in ornekleri_oku():
            (ayarlar.GORUNTU_KLASORU / f"{sayfa}__{bozulma}.png").write_bytes(ekran_al(surucu, sayfa, bozulma))
    finally:
        surucu.quit()
    print(f"{len(list(ayarlar.GORUNTU_KLASORU.glob('*.png')))} görüntü kaydedildi: {ayarlar.GORUNTU_KLASORU}")


if __name__ == "__main__":
    veri_topla()
