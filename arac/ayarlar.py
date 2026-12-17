"""Yakalama ve değerlendirmenin ortak sabitleri (adresler, pencere, tohum, sayfalar, dosya yolları) ve etiket okuyucu."""

import csv
import os
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent

MAGAZA_URL = os.environ.get("MAGAZA_URL", "http://localhost:5000")
SELENIUM_URL = os.environ.get("SELENIUM_URL")  # Tanımlı değilse yerel headless Chrome kullanılır.

PENCERE_GENISLIK = 1280
PENCERE_YUKSEKLIK = 1000
BEKLEME_SURESI = 15  # saniye
CEKIM_SAYISI = 3  # gürültü kontrolünde her sayfanın çekim sayısı

TOHUM = 42
TEKRAR_TOHUMLARI = range(10)

SAYFALAR = {
    "anasayfa": "/",
    "urunler": "/urunler",
    "urun": "/urun/1",
    "sepet": "/sepet",
}

CLIP_MODELI = "openai/clip-vit-base-patch32"
DINO_MODELI = "facebook/dinov2-small"

ETIKETLER = KOK / "veri" / "etiketler.csv"
GORUNTU_KLASORU = KOK / "veri" / "goruntuler"
SONUC_KLASORU = KOK / "sonuclar"


def etiketleri_oku():
    """etiketler.csv satırlarını (sayfa, bozulma, etiket, gerekce) sözlük listesi olarak döndürür."""
    with open(ETIKETLER, encoding="utf-8") as f:
        return list(csv.DictReader(f))
