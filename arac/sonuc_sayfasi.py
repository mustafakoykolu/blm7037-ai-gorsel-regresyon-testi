"""Sonuç sayfası (:8000): seçilen bozulmayı canlı karşılaştırır ve önceden hesaplanmış toplu sonuçları gösterir."""

import csv
import json
import time

from flask import Flask, render_template, request, send_from_directory
from PIL import Image

from arac import ayarlar, yakala, yontemler

app = Flask(__name__)

CANLI_YONTEMLER = {
    "Piksel farkı": yontemler.piksel_farki,
    "SSIM": yontemler.ssim_farki,
    "CLIP": yontemler.clip_mesafesi,
    "DINOv2": yontemler.dino_mesafesi,
}


def json_oku(ad):
    yol = ayarlar.SONUC_KLASORU / ad
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else None


def etiketleri_oku():
    """(sayfa, bozulma) -> etiket sözlüğü."""
    with open(ayarlar.ETIKETLER, encoding="utf-8") as f:
        return {(s["sayfa"], s["bozulma"]): s["etiket"] for s in csv.DictReader(f)}


def canli_karsilastir(sayfa, bozulma):
    """Temiz ve bozuk sayfayı o anda çeker, dört skoru hesaplar ve eşiklerle karar verir."""
    surucu = yakala.surucu_ac()
    try:
        temiz = yakala.png_dizisi(yakala.ekran_al(surucu, sayfa)).astype("uint8")
        bozuk = yakala.png_dizisi(yakala.ekran_al(surucu, sayfa, bozulma)).astype("uint8")
    finally:
        surucu.quit()

    klasor = ayarlar.SONUC_KLASORU / "canli"
    klasor.mkdir(parents=True, exist_ok=True)
    kutulu, _ = yontemler.fark_kutulari(temiz, bozuk)
    for ad, goruntu in [("temiz", temiz), ("bozuk", bozuk), ("kutulu", kutulu)]:
        Image.fromarray(goruntu).save(klasor / f"{ad}.png")

    esikler = json_oku("esikler.json")
    dogru_cevap = etiketleri_oku()[(sayfa, bozulma)]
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
        "surum": int(time.time()),
    }


@app.route("/", methods=["GET"])
@app.route("/karsilastir", methods=["POST"])
def ana_sayfa():
    etiketler = etiketleri_oku()
    canli, uyari = None, None
    secili = (request.form.get("sayfa", "urun"), request.form.get("bozulma", "renk_tonu"))
    if request.method == "POST":
        if secili not in etiketler:
            uyari = "Bu sayfa ve bozulma çifti etiketler.csv içinde yok."
        else:
            try:
                canli = canli_karsilastir(*secili)
            except Exception as hata:  # noqa: BLE001 - Selenium'a ulaşılamazsa sayfa çökmemeli.
                uyari = f"Canlı karşılaştırma yapılamadı (Selenium veya mağaza kapalı olabilir): {type(hata).__name__}"
    return render_template(
        "sonuc.html",
        sayfalar=list(dict.fromkeys(s for s, _ in etiketler)),
        bozulmalar=list(dict.fromkeys(b for _, b in etiketler)),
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
