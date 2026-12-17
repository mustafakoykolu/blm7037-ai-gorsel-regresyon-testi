"""Kural tabanlı sınıflandırıcı: eşik kuralları."""

from PIL import Image, ImageDraw

from tests.helpers import make_page_image
from visionguard import config
from visionguard.classifiers.rule_based import RuleBasedClassifier, only_color_changed
from visionguard.compare import CompareResult, compare_images

PAGE = config.PAGES_BY_NAME["products"]


def saved_result(tmp_path, baseline, current):
    result = compare_images("products", baseline, current)
    result.baseline_path = str(tmp_path / "b.png")
    result.current_path = str(tmp_path / "c.png")
    baseline.save(result.baseline_path)
    current.save(result.current_path)
    return result


def text_image(color):
    image = Image.new("RGB", (600, 400), "white")
    ImageDraw.Draw(image).rectangle([20, 40, 60, 50], fill=color)
    return image


def test_large_change_is_major_layout_shift():
    result = CompareResult("products", 0.5, 0.4, regions=[(0, 0, 100, 80)], image_size=(100, 100))
    verdict = RuleBasedClassifier().classify(result, PAGE)
    assert (verdict.category, verdict.severity, verdict.is_bug) == ("layout_shift", "major", True)
    assert verdict.provider == "rule_based"


def test_single_color_change_is_color_contrast(tmp_path):
    result = saved_result(tmp_path, text_image((30, 30, 30)), text_image((214, 214, 214)))
    assert only_color_changed(result)
    assert RuleBasedClassifier().classify(result, PAGE).category == "color_contrast"


def test_shape_change_is_not_color_only(tmp_path):
    result = saved_result(tmp_path, make_page_image(), make_page_image(with_button=False))
    assert not only_color_changed(result)


def test_color_check_without_images_is_false():
    result = CompareResult("products", 0.9, 0.01, regions=[(0, 0, 5, 5)], image_size=(100, 100))
    assert not only_color_changed(result)


def test_other_differences_count_as_bug_with_enough_confidence(tmp_path):
    result = saved_result(tmp_path, make_page_image(), make_page_image(shift=2))
    verdict = RuleBasedClassifier().classify(result, PAGE)
    assert verdict.is_bug and verdict.confidence >= config.CONFIDENCE_THRESHOLD
