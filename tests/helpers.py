"""Testlerde ortak yardımcılar: sentetik görüntüler ve sahte YZ kararları."""

from PIL import Image, ImageDraw

from visionguard.classifiers.base import Verdict


def make_page_image(size=(200, 150), button_color=(47, 111, 221), with_button=True, shift=0):
    """Basit bir 'sayfa': başlık çubuğu, metin satırları ve bir buton."""
    image = Image.new("RGB", size, (246, 247, 249))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, size[0], 20], fill=(31, 45, 61))
    for row in range(3):
        y = 35 + row * 15 + shift
        draw.rectangle([10 + shift, y, 150 + shift, y + 6], fill=(40, 40, 40))
    if with_button:
        draw.rectangle([10 + shift, 100 + shift, 70 + shift, 120 + shift], fill=button_color)
    return image


def make_verdict(category="missing_element", is_bug=True, confidence=0.9, severity="critical"):
    return Verdict(
        category=category,
        is_bug=is_bug,
        severity=severity,
        confidence=confidence,
        affected_area="Sağ sütun",
        explanation_tr="Sepete ekle butonu görünmüyor.",
        suggested_title="Sepete ekle butonu kayboldu",
        provider="fake",
    )


class FakeClassifier:
    """Sabit bir karar döndüren sınıflandırıcı (gerçek API çağrısı yapmaz)."""

    name = "fake"

    def __init__(self, verdict=None, error=None):
        self.verdict = verdict or make_verdict()
        self.error = error
        self.calls = 0

    def classify(self, result, page):
        self.calls += 1
        if self.error:
            raise self.error
        return self.verdict
