"""CLIP ve DINOv2 ağırlıklarını Hugging Face önbelleğine indirir (imaj kurulurken bir kez çalışır)."""

from transformers import AutoImageProcessor, AutoModel, CLIPModel, CLIPProcessor

from arac import ayarlar

if __name__ == "__main__":
    CLIPModel.from_pretrained(ayarlar.CLIP_MODELI)
    CLIPProcessor.from_pretrained(ayarlar.CLIP_MODELI)
    AutoModel.from_pretrained(ayarlar.DINO_MODELI)
    AutoImageProcessor.from_pretrained(ayarlar.DINO_MODELI)
    print("Modeller indirildi:", ayarlar.CLIP_MODELI, ayarlar.DINO_MODELI)
