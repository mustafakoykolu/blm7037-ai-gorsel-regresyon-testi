"""Klasik karşılaştırma: piksel farkı, SSIM ve fark bölgelerinin kutulanması."""

from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageDraw
from skimage.metrics import structural_similarity

from visionguard import config


@dataclass
class CompareResult:
    page: str
    ssim: float
    diff_ratio: float
    regions: list = field(default_factory=list)  # (x, y, w, h) kutuları
    image_size: tuple = (0, 0)
    baseline_path: str = ""
    current_path: str = ""
    diff_path: str = ""

    def region_area_ratio(self):
        """Kutuların kapladığı alanın sayfaya oranı (kutular birleşik sayılmaz)."""
        width, height = self.image_size
        if not width or not height:
            return 0.0
        return min(1.0, sum(w * h for _, _, w, h in self.regions) / (width * height))


def is_different(ssim, diff_ratio, ssim_threshold=config.SSIM_THRESHOLD, ratio_threshold=config.DIFF_RATIO_THRESHOLD):
    """SSIM eşiğin altındaysa veya fark oranı eşiği aşıyorsa fark vardır."""
    return ssim < ssim_threshold or diff_ratio > ratio_threshold


def changed_mask(baseline, current, tolerance=config.PIXEL_TOLERANCE):
    """Herhangi bir kanalı tolerans üstünde değişen pikseller için True maskesi."""
    if baseline.size != current.size:
        raise ValueError(
            f"Görüntü boyutları farklı: baseline {baseline.size}, güncel {current.size}. "
            "Baseline aynı pencere boyutuyla yeniden alınmalı."
        )
    a = np.asarray(baseline.convert("RGB"), dtype=np.int16)
    b = np.asarray(current.convert("RGB"), dtype=np.int16)
    return np.abs(a - b).max(axis=2) > tolerance


def find_regions(mask, min_area=config.MIN_REGION_AREA):
    """Değişen pikselleri yakın komşularıyla birleştirip dış kutularını bulur."""
    image = mask.astype(np.uint8) * 255
    image = cv2.dilate(image, np.ones((9, 9), np.uint8), iterations=2)
    contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(contour) for contour in contours]
    boxes = [box for box in boxes if box[2] * box[3] >= min_area]
    return sorted(boxes, key=lambda box: (box[1], box[0]))


def compare_images(page, baseline, current):
    mask = changed_mask(baseline, current)
    gray_a = np.asarray(baseline.convert("L"))
    gray_b = np.asarray(current.convert("L"))
    ssim = float(structural_similarity(gray_a, gray_b, data_range=255))
    return CompareResult(
        page=page,
        ssim=ssim,
        diff_ratio=float(mask.mean()),
        regions=find_regions(mask) if mask.any() else [],
        image_size=baseline.size,
    )


def draw_regions(current, regions):
    """Güncel görüntünün üstüne fark bölgelerini kırmızı kutuyla çizer."""
    image = current.convert("RGB").copy()
    draw = ImageDraw.Draw(image)
    for x, y, w, h in regions:
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(230, 0, 0), width=3)
    return image


def load_image(path):
    with Image.open(path) as image:
        return image.convert("RGB")
