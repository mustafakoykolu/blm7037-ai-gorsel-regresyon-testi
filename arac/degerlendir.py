"""Skorları hesaplar, eşik seçer, P/R/F1 ölçer ve sonuclar/ klasörüne tablo, JSON ve grafik yazar."""

import csv
import json
import platform
from datetime import datetime
from importlib.metadata import version

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from arac import ayarlar, raporla, yontemler

# Tablodaki ad -> skorlar.csv sütunu ve skoru üreten fonksiyon.
YONTEMLER = {
    "Piksel farkı": ("piksel", yontemler.piksel_farki),
    "SSIM": ("ssim", yontemler.ssim_farki),
    "CLIP": ("clip", yontemler.clip_mesafesi),
    "DINOv2": ("dino", yontemler.dino_mesafesi),
    "CLIP (tam sayfa)": ("clip_tam", lambda a, b: yontemler.clip_mesafesi(a, b, kesit=False)),
    "DINOv2 (tam sayfa)": ("dino_tam", lambda a, b: yontemler.dino_mesafesi(a, b, kesit=False)),
}
NAIF = "Naif (piksel > 0)"


def skorlari_hesapla():
    """etiketler.csv içindeki her örnek için 6 skoru hesaplar ve skorlar.csv'ye yazar."""
    satirlar = [{k: s[k] for k in ("sayfa", "bozulma", "etiket")} for s in ayarlar.etiketleri_oku()]
    temizler = {s: yontemler.goruntu_oku(ayarlar.GORUNTU_KLASORU / f"{s}__temiz.png") for s in ayarlar.SAYFALAR}
    for satir in satirlar:
        temiz = temizler[satir["sayfa"]]
        bozuk = yontemler.goruntu_oku(ayarlar.GORUNTU_KLASORU / f"{satir['sayfa']}__{satir['bozulma']}.png")
        for sutun, fonksiyon in YONTEMLER.values():
            satir[sutun] = fonksiyon(temiz, bozuk)
    with open(ayarlar.SONUC_KLASORU / "skorlar.csv", "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=list(satirlar[0]), lineterminator="\n")
        yazici.writeheader()
        yazici.writerows(satirlar)
    return satirlar


def esik_sec(skorlar, y):
    """Kalibrasyon F1'ini en yüksek yapan eşik; adaylar ardışık ortalamalar, eşitlikte büyük eşik."""
    degerler = np.unique(skorlar)
    adaylar = (degerler[:-1] + degerler[1:]) / 2 if len(degerler) > 1 else degerler
    f1ler = [f1_score(y, skorlar > t, zero_division=0) for t in adaylar]
    en_iyi = max(f1ler)
    return float(max(t for t, f in zip(adaylar, f1ler) if f == en_iyi))


def bol(y, tohum):
    """Etikete göre tabakalı 32 kalibrasyon / 32 test indisleri."""
    return train_test_split(np.arange(len(y)), test_size=0.5, stratify=y, random_state=tohum)


def olc(y, tahmin):
    """Hata sınıfı için P/R/F1, doğruluk ve karışıklık matrisi ([[GN, YP], [YN, DP]])."""
    return {
        "precision": precision_score(y, tahmin, zero_division=0),
        "recall": recall_score(y, tahmin, zero_division=0),
        "f1": f1_score(y, tahmin, zero_division=0),
        "dogruluk": accuracy_score(y, tahmin),
        "karisiklik": confusion_matrix(y, tahmin, labels=[0, 1]).tolist(),
    }


def tek_bolme(skor, y, tohum):
    """Bir tohum için (yöntem -> eşik) ve (yöntem -> test metrikleri) döndürür."""
    kal, test = bol(y, tohum)
    esikler = {ad: esik_sec(skor[ad][kal], y[kal]) for ad in YONTEMLER}
    metrikler = {ad: olc(y[test], skor[ad][test] > esikler[ad]) for ad in YONTEMLER}
    metrikler[NAIF] = olc(y[test], skor["Piksel farkı"][test] > 0)
    return esikler, metrikler


def gorulmemis_bozulma(skor, y, bozulma):
    """Her turda bir bozulma türünü dışarıda bırakır, eşiği kalan türlerle seçer; 64 örneğin metriklerini ve AUC'yi döndürür."""
    sonuc = {}
    for ad in YONTEMLER:
        tahmin = np.zeros(len(y), dtype=int)
        for tur in np.unique(bozulma):
            disarida = bozulma == tur
            tahmin[disarida] = skor[ad][disarida] > esik_sec(skor[ad][~disarida], y[~disarida])
        sonuc[ad] = {**olc(y, tahmin), "auc": float(roc_auc_score(y, skor[ad]))}
    return sonuc


def ortam_bilgisi():
    paketler = ["numpy", "scikit-image", "opencv-python-headless", "scikit-learn", "torch", "transformers", "selenium"]
    gurultu = json.loads((ayarlar.SONUC_KLASORU / "gurultu.json").read_text(encoding="utf-8"))
    return {
        "python": platform.python_version(),
        **{p: version(p) for p in paketler},
        "chrome": gurultu["tarayici"],
        "modeller": [ayarlar.CLIP_MODELI, ayarlar.DINO_MODELI],
        "tohum": ayarlar.TOHUM,
        "tekrar_tohumlari": list(ayarlar.TEKRAR_TOHUMLARI),
        "pencere": [ayarlar.PENCERE_GENISLIK, ayarlar.PENCERE_YUKSEKLIK],
        "tarih": datetime.now().isoformat(timespec="seconds"),
    }


def json_yaz(ad, veri):
    (ayarlar.SONUC_KLASORU / ad).write_text(json.dumps(veri, indent=2, ensure_ascii=False), encoding="utf-8")


def degerlendir():
    satirlar = skorlari_hesapla()
    y = np.array([s["etiket"] == "hata" for s in satirlar], dtype=int)
    skor = {ad: np.array([s[sutun] for s in satirlar]) for ad, (sutun, _) in YONTEMLER.items()}

    esikler, metrikler = tek_bolme(skor, y, ayarlar.TOHUM)
    tekrarlar = [tek_bolme(skor, y, t)[1] for t in ayarlar.TEKRAR_TOHUMLARI]
    for ad in metrikler:
        f1ler = [t[ad]["f1"] for t in tekrarlar]
        metrikler[ad].update(f1_ort=float(np.mean(f1ler)), f1_std=float(np.std(f1ler)), f1_tohumlar=f1ler)

    gorulmemis = gorulmemis_bozulma(skor, y, np.array([s["bozulma"] for s in satirlar]))

    # Bozulma bazında: tohum 42 eşikleriyle her yöntemin 4 sayfadan kaçında yanıldığı.
    bozulmalar = {}
    for i, s in enumerate(satirlar):
        yeni = {"bozulma": s["bozulma"], "etiket": s["etiket"], "yanlis": dict.fromkeys(YONTEMLER, 0)}
        satir = bozulmalar.setdefault(s["bozulma"], yeni)
        for ad in YONTEMLER:
            satir["yanlis"][ad] += int((skor[ad][i] > esikler[ad]) != y[i])
    bozulma_bazinda = list(bozulmalar.values())

    json_yaz("esikler.json", esikler)
    json_yaz(
        "metrikler.json",
        {
            "tohum": ayarlar.TOHUM,
            "tekrar_tohumlari": list(ayarlar.TEKRAR_TOHUMLARI),
            "yontemler": metrikler,
            "gorulmemis_bozulma": gorulmemis,
            "bozulma_bazinda": bozulma_bazinda,
        },
    )
    json_yaz("ortam.json", ortam_bilgisi())
    raporla.ozet_yaz(metrikler, gorulmemis, bozulma_bazinda)
    raporla.grafikleri_ciz(metrikler, skor, y, esikler)
    print((ayarlar.SONUC_KLASORU / "ozet.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    degerlendir()
