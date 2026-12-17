"""compare.py: eşdeğer parçalama ve sınır değer analizi."""

import pytest
from PIL import Image

from tests.helpers import make_page_image
from visionguard.compare import CompareResult, compare_images, draw_regions, find_regions, is_different


@pytest.mark.parametrize(
    ("ssim", "expected"),
    [(0.994, True), (0.995, False), (0.996, False)],  # SSIM eşiği 0,995
)
def test_ssim_threshold_boundaries(ssim, expected):
    assert is_different(ssim, 0.0) is expected


@pytest.mark.parametrize(
    ("ratio", "expected"),
    [(0.00009, False), (0.0001, False), (0.00011, True)],  # fark oranı eşiği %0,01
)
def test_diff_ratio_threshold_boundaries(ratio, expected):
    assert is_different(1.0, ratio) is expected


def test_page_specific_thresholds_are_stricter():
    assert is_different(0.996, 0.0, ssim_threshold=0.997)
    assert not is_different(0.996, 0.0)


def test_identical_images_have_no_difference():
    image = make_page_image()
    result = compare_images("home", image, image.copy())
    assert result.ssim == pytest.approx(1.0)
    assert result.diff_ratio == 0.0
    assert result.regions == []


def test_missing_button_is_found_as_one_region():
    result = compare_images("detail", make_page_image(), make_page_image(with_button=False))
    assert is_different(result.ssim, result.diff_ratio)
    assert len(result.regions) == 1
    x, y, w, h = result.regions[0]
    assert x <= 10 and y <= 100 and x + w >= 70 and y + h >= 120


def test_small_channel_change_below_tolerance_is_ignored():
    baseline = make_page_image(button_color=(47, 111, 221))
    current = make_page_image(button_color=(50, 115, 226))  # en fazla 5 birim fark
    assert compare_images("home", baseline, current).diff_ratio == 0.0


def test_different_sizes_give_clear_error():
    with pytest.raises(ValueError, match="boyutları farklı"):
        compare_images("home", Image.new("RGB", (100, 100)), Image.new("RGB", (100, 120)))


def test_tiny_regions_are_filtered_as_noise():
    import numpy as np

    mask = np.zeros((100, 100), dtype=bool)
    assert find_regions(mask) == []
    mask[50, 50] = True  # tek piksel genişletmeden sonra bile küçük kalırsa elenir
    assert find_regions(mask, min_area=10_000) == []


def test_region_area_ratio():
    result = CompareResult("home", 0.9, 0.1, regions=[(0, 0, 50, 50)], image_size=(100, 100))
    assert result.region_area_ratio() == pytest.approx(0.25)
    assert CompareResult("home", 1.0, 0.0).region_area_ratio() == 0.0


def test_draw_regions_paints_red_box():
    image = Image.new("RGB", (50, 50), "white")
    boxed = draw_regions(image, [(10, 10, 20, 20)])
    assert boxed.getpixel((10, 10)) == (230, 0, 0)
    assert image.getpixel((10, 10)) == (255, 255, 255)  # orijinal değişmez
