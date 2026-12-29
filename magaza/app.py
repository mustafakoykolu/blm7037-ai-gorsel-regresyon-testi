"""Köşe Kitapçı: bozulmaları URL parametresiyle açılan dört sayfalık demo mağaza."""

from flask import Flask, abort, render_template, request, url_for

app = Flask(__name__)

# Ad -> etiket. Her bozulma static/bozulmalar.css içinde tek bir kuraldır.
BOZULMALAR = {
    "buton_yok": "hata",
    "menu_yok": "hata",
    "metin_tasmasi": "hata",
    "ust_uste_binme": "hata",
    "gorsel_kirik": "hata",
    "fiyat_okunmaz": "hata",
    "duzen_bozuk": "kozmetik",
    "baslik_kesik": "hata",
    "renk_tonu": "kozmetik",
    "kayma_1px": "kozmetik",
    "kose_yuvarlama": "kozmetik",
    "golge": "kozmetik",
    "harf_araligi": "kozmetik",
    "kalin_baslik": "kozmetik",
    "dolgu": "kozmetik",
    "arka_plan_tonu": "kozmetik",
}

KITAPLAR = [
    {
        "no": 1,
        "ad": "Kayıp Şehrin Haritası",
        "yazar": "Deniz Aydın",
        "fiyat": "145,00 TL",
        "kapak": "kapak1.svg",
        "aciklama": "Eski bir haritanın peşine düşen genç bir kartografın, unutulmuş bir liman şehrinde geçen yolculuğu.",
    },
    {
        "no": 2,
        "ad": "Çınar Altında Sohbetler",
        "yazar": "Selin Kaya",
        "fiyat": "98,50 TL",
        "kapak": "kapak2.svg",
        "aciklama": "Bir mahalle kahvesinde kırk yıl boyunca anlatılan hikâyelerden derlenmiş öyküler.",
    },
    {
        "no": 3,
        "ad": "Gece Yarısı Treni",
        "yazar": "Murat Öz",
        "fiyat": "120,00 TL",
        "kapak": "kapak3.svg",
        "aciklama": "Ankara'dan Kars'a giden son trende tanışan yedi yolcunun bir gecesi.",
    },
    {
        "no": 4,
        "ad": "Denizin Öteki Yüzü",
        "yazar": "Ayşe Güler",
        "fiyat": "132,00 TL",
        "kapak": "kapak4.svg",
        "aciklama": "Ege kıyısında bir balıkçı ailesinin üç kuşak boyunca denizle kurduğu bağ.",
    },
    {
        "no": 5,
        "ad": "Küçük Bahçenin Sırrı",
        "yazar": "Emre Çelik",
        "fiyat": "87,00 TL",
        "kapak": "kapak5.svg",
        "aciklama": "Büyükannesinin bahçesinde eski bir sandık bulan çocuğun yaz tatili.",
    },
    {
        "no": 6,
        "ad": "Işıkların Söndüğü Gün",
        "yazar": "Zeynep Ünal",
        "fiyat": "156,00 TL",
        "kapak": "kapak6.svg",
        "aciklama": "Bütün şehrin elektriğinin kesildiği bir günde birbirine dokunan hayatlar.",
    },
]

SEPET = {"kitaplar": [KITAPLAR[0], KITAPLAR[2]], "toplam": "265,00 TL"}


def sayfa_ciz(sablon, **veri):
    """Şablonu, URL'deki bozulmaya göre çizer; bilinmeyen bozulma 400 döner."""
    bozulma = request.args.get("bozulma", "")
    if bozulma and bozulma not in BOZULMALAR:
        abort(400, f"Bilinmeyen bozulma: {bozulma}")

    def gorsel(dosya):
        # gorsel_kirik tek CSS dışı bozulmadır: adres var olmayan bir dosyaya çevrilir.
        if bozulma == "gorsel_kirik":
            dosya = "yok-" + dosya
        return url_for("static", filename="img/" + dosya)

    return render_template(sablon, bozulma=bozulma, gorsel=gorsel, **veri)


@app.route("/")
def anasayfa():
    return sayfa_ciz("anasayfa.html", kitap=KITAPLAR[2])


@app.route("/urunler")
def urunler():
    return sayfa_ciz("urunler.html", kitaplar=KITAPLAR)


@app.route("/urun/<int:no>")
def urun(no):
    if not 1 <= no <= len(KITAPLAR):
        abort(404)
    return sayfa_ciz("urun.html", kitap=KITAPLAR[no - 1])


@app.route("/sepet")
def sepet():
    return sayfa_ciz("sepet.html", sepet=SEPET)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
