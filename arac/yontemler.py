"""Dört karşılaştırma yöntemi (piksel, SSIM, CLIP, DINOv2), değişen bölge ve gösterim için fark kutuları."""

from functools import lru_cache

import cv2
import numpy as np
import torch
from PIL import Image
from skimage.metrics import structural_similarity

from arac import ayarlar

MODEL_BOYUTU = 224
PAY = 16  # değişen bölge kutusunun her yandaki payı (px)


def goruntu_oku(yol):
    """PNG dosyasını RGB uint8 NumPy dizisi olarak okur."""
    return np.asarray(Image.open(yol).convert("RGB"))


def fark_maskesi(a, b):
    """En az bir renk kanalı farklı olan pikseller True olur."""
    return (a != b).any(axis=2)


def piksel_farki(a, b):
    """Değişen piksel oranı."""
    return float(fark_maskesi(a, b).mean())


def ssim_farki(a, b):
    """1 - SSIM, gri tonlamalı tam sayfada."""
    gri_a = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    gri_b = cv2.cvtColor(b, cv2.COLOR_RGB2GRAY)
    return float(1 - structural_similarity(gri_a, gri_b, data_range=255))


def degisen_bolge(a, b):
    """Farklı piksellerin sınır kutusu: 16 px pay, en az 224x224. Fark yoksa None."""
    satirlar, sutunlar = np.where(fark_maskesi(a, b))
    if len(satirlar) == 0:
        return None
    yukseklik, genislik = a.shape[:2]
    # Bitiş indisi dahil değil, bu yüzden max + 1.
    x0, x1 = _aralik(sutunlar.min() - PAY, sutunlar.max() + 1 + PAY, genislik)
    y0, y1 = _aralik(satirlar.min() - PAY, satirlar.max() + 1 + PAY, yukseklik)
    return int(x0), int(y0), int(x1), int(y1)


def _aralik(bas, son, sinir):
    """[bas, son) aralığını görüntü içinde tutar ve gerekirse ortasından 224'e genişletir."""
    bas, son = max(bas, 0), min(son, sinir)
    if son - bas < MODEL_BOYUTU:
        orta = (bas + son) // 2
        bas = min(max(orta - MODEL_BOYUTU // 2, 0), sinir - MODEL_BOYUTU)
        son = bas + MODEL_BOYUTU
    return bas, son


@lru_cache(maxsize=1)
def _clip():
    from transformers import CLIPModel, CLIPProcessor

    return CLIPModel.from_pretrained(ayarlar.CLIP_MODELI).eval(), CLIPProcessor.from_pretrained(ayarlar.CLIP_MODELI)


@lru_cache(maxsize=1)
def _dino():
    from transformers import AutoImageProcessor, AutoModel

    return AutoModel.from_pretrained(ayarlar.DINO_MODELI).eval(), AutoImageProcessor.from_pretrained(
        ayarlar.DINO_MODELI
    )


def _model_girdisi(isleyici, goruntuler):
    # İşlemcinin ortadan kırpması kenarları atardı; görüntüyü doğrudan 224x224'e küçültüyoruz.
    kucuk = [Image.fromarray(g).resize((MODEL_BOYUTU, MODEL_BOYUTU), Image.BICUBIC) for g in goruntuler]
    return isleyici(images=kucuk, return_tensors="pt", do_resize=False, do_center_crop=False)["pixel_values"]


def _kesitler(a, b, kesit):
    """Karşılaştırılacak iki görüntü parçası; fark yoksa None."""
    bolge = degisen_bolge(a, b)
    if bolge is None:
        return None
    if not kesit:
        return a, b
    x0, y0, x1, y1 = bolge
    return a[y0:y1, x0:x1], b[y0:y1, x0:x1]


def _kosinus_mesafesi(e):
    return float(1 - torch.nn.functional.cosine_similarity(e[0:1], e[1:2]).item())


@torch.no_grad()
def clip_mesafesi(a, b, kesit=True):
    """1 - kosinüs benzerliği, CLIP ViT-B/32 görüntü embedding'leri."""
    parcalar = _kesitler(a, b, kesit)
    if parcalar is None:
        return 0.0
    model, isleyici = _clip()
    # CLIP görüntü embedding'i: görüntü kodlayıcısının havuzlanmış çıktısı + izdüşüm katmanı (512 boyut).
    havuz = model.vision_model(pixel_values=_model_girdisi(isleyici, parcalar)).pooler_output
    return _kosinus_mesafesi(model.visual_projection(havuz))


@torch.no_grad()
def dino_mesafesi(a, b, kesit=True):
    """1 - kosinüs benzerliği, DINOv2 small CLS embedding'leri."""
    parcalar = _kesitler(a, b, kesit)
    if parcalar is None:
        return 0.0
    model, isleyici = _dino()
    cikti = model(pixel_values=_model_girdisi(isleyici, parcalar))
    return _kosinus_mesafesi(cikti.last_hidden_state[:, 0])


def fark_kutulari(a, b):
    """Fark bölgelerini kırmızı çerçeveyle bozuk görüntünün üzerine çizer; (görüntü, kutular) döndürür."""
    maske = fark_maskesi(a, b).astype(np.uint8) * 255
    maske = cv2.dilate(maske, np.ones((5, 5), np.uint8), iterations=3)
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    kutular = [cv2.boundingRect(k) for k in konturlar]
    kutular = [(x, y, gen, yuk) for x, y, gen, yuk in kutular if gen >= 20 or yuk >= 20]  # 20 px'ten küçükler atılır
    cizim = b.copy()
    for x, y, gen, yuk in kutular:
        cv2.rectangle(cizim, (x, y), (x + gen - 1, y + yuk - 1), (220, 30, 30), 3)
    return cizim, kutular
