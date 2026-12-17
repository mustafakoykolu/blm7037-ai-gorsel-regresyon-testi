"""API gerektirmeyen yedek sınıflandırıcı: aynı JSON'u basit eşiklerle üretir."""

import time
from pathlib import Path

import numpy as np

from visionguard.classifiers.base import Classifier, Verdict
from visionguard.compare import load_image

LARGE_CHANGE = 0.30
SMALL_REGION = 0.05


def foreground(pixels, tolerance=16):
    """Bölgenin en sık rengini zemin sayıp ondan farklı pikselleri işaretler."""
    flat = pixels.reshape(-1, 3)
    colors, counts = np.unique(flat, axis=0, return_counts=True)
    background = colors[counts.argmax()].astype(np.int16)
    return np.abs(pixels.astype(np.int16) - background).max(axis=2) > tolerance


def only_color_changed(result):
    """Tek bölgede şekiller aynı kalıp yalnızca renk değiştiyse True."""
    if not (result.baseline_path and result.current_path and Path(result.baseline_path).exists()):
        return False
    x, y, w, h = result.regions[0]
    before = np.asarray(load_image(result.baseline_path))[y : y + h, x : x + w]
    after = np.asarray(load_image(result.current_path))[y : y + h, x : x + w]
    shape_mismatch = (foreground(before) != foreground(after)).mean()
    return shape_mismatch < 0.02


class RuleBasedClassifier(Classifier):
    name = "rule_based"

    def classify(self, result, page):
        start = time.perf_counter()
        category, severity, confidence, explanation = self.apply_rules(result)
        return Verdict(
            category=category,
            is_bug=True,
            severity=severity,
            confidence=confidence,
            affected_area=f"{page.title}, {len(result.regions)} bölge",
            explanation_tr=explanation,
            suggested_title=f"{page.title} sayfasında görsel fark",
            provider=self.name,
            latency_ms=(time.perf_counter() - start) * 1000,
        )

    def apply_rules(self, result):
        area = result.region_area_ratio()
        if area > LARGE_CHANGE:
            return (
                "layout_shift",
                "major",
                0.80,
                f"Sayfanın yaklaşık %{area * 100:.0f}'i değişti; sayfa düzeni bozulmuş olabilir.",
            )
        if len(result.regions) == 1 and area < SMALL_REGION and only_color_changed(result):
            return (
                "color_contrast",
                "minor",
                0.75,
                "Tek ve küçük bir bölgede yalnızca renk değişti; okunabilirlik etkilenmiş olabilir.",
            )
        return (
            "layout_shift",
            "minor",
            0.75,
            f"{len(result.regions)} bölgede görsel fark var. Kural tabanlı mod farkın zararsız "
            "veya kasıtlı olup olmadığını ayırt edemediği için hata kabul edildi.",
        )
