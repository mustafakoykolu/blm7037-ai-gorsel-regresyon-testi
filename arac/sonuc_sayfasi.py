"""Sonuç sayfası (:8000): seçilen bozulmayı canlı karşılaştırır ve önceden hesaplanmış toplu sonuçları gösterir."""

import json
import time

from flask import Flask, render_template, request, send_from_directory
from PIL import Image
from selenium.common.exceptions import WebDriverException
from urllib3.exceptions import MaxRetryError

from arac import ayarlar, degerlendir, yakala, yontemler

app = Flask(__name__)

# Canlı karşılaştırma dört ana yöntemi kullanır; adlar esikler.json anahtarlarıyla aynıdır.
CANLI_YONTEMLER = {ad: f for ad, (_, f) in degerlendir.YONTEMLER.items() if "tam sayfa" not in ad}


def json_oku(ad):
    yol = ayarlar.SONUC_KLASORU / ad
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else None


def ekranlari_al(sayfa, bozulma):
    """Temiz ve bozuk sayfayı Selenium ile o anda çeker, PNG baytlarını döndürür."""
    surucu = yakala.surucu_ac()
    try:
        return yakala.ekran_al(surucu, sayfa), yakala.ekran_al(surucu, sayfa, bozulma)
    finally:
        surucu.quit()


def canli_karsilastir(sayfa, bozulma, temiz_png, bozuk_png, dogru_cevap, esikler):
    """Görüntüleri sonuclar/canli/ altına yazar, dört skoru hesaplar ve eşiklerle karar verir."""
    klasor = ayarlar.SONUC_KLASORU / "canli"
    klasor.mkdir(parents=True, exist_ok=True)
    (klasor / "temiz.png").write_bytes(temiz_png)
    (klasor / "bozuk.png").write_bytes(bozuk_png)
    temiz, bozuk = yakala.png_dizisi(temiz_png), yakala.png_dizisi(bozuk_png)
    Image.fromarray(yontemler.fark_kutulari(temiz, bozuk)[0]).save(klasor / "kutulu.png")

    satirlar = []
    for ad, fonksiyon in CANLI_YONTEMLER.items():
        skor = fonksiyon(temiz, bozuk)
        karar = "hata" if skor > esikler[ad] else "kozmetik"
        satirlar.append(
            {"yontem": ad, "skor": skor, "esik": esikler[ad], "karar": karar, "dogru": karar == dogru_cevap}
        )
    return {
        "sayfa": sayfa,
        "bozulma": bozulma,
        "dogru_cevap": dogru_cevap,
        "satirlar": satirlar,
        "surum": int(time.time()),  # tarayıcı eski görüntüyü önbellekten göstermesin
    }


@app.route("/", methods=["GET"])
@app.route("/karsilastir", methods=["POST"])
def ana_sayfa():
    etiketler = {(s["sayfa"], s["bozulma"]): s["etiket"] for s in ayarlar.etiketleri_oku()}
    esikler = json_oku("esikler.json")
    canli, uyari = None, None
    secili = (request.form.get("sayfa", "urun"), request.form.get("bozulma", "renk_tonu"))
    if request.method == "POST":
        if secili not in etiketler:
            uyari = "Bu sayfa ve bozulma çifti etiketler.csv içinde yok."
        elif esikler is None:
            uyari = "sonuclar/esikler.json bulunamadı. Önce python -m arac.degerlendir çalıştırın."
        else:
            try:
                pngler = ekranlari_al(*secili)
            except (WebDriverException, MaxRetryError) as hata:  # Selenium'a ulaşılamazsa sayfa çökmez.
                uyari = f"Canlı karşılaştırma yapılamadı (Selenium veya mağaza kapalı olabilir): {type(hata).__name__}"
            else:
                canli = canli_karsilastir(*secili, *pngler, etiketler[secili], esikler)
    return render_template(
        "sonuc.html",
        sayfalar=list(ayarlar.SAYFALAR),
        bozulmalar=list(dict.fromkeys(b for _, b in etiketler)),  # sırayı koruyarak tekrarsız
        secili=secili,
        canli=canli,
        uyari=uyari,
        metrikler=json_oku("metrikler.json"),
        gurultu=json_oku("gurultu.json"),
        ortam=json_oku("ortam.json"),
    )


@app.route("/sonuclar/<path:dosya>")
def sonuc_dosyasi(dosya):
    return send_from_directory(ayarlar.SONUC_KLASORU, dosya)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
