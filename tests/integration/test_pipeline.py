"""Tümleştirme: yakalama (sahte) + karşılaştırma + sahte YZ + karar + olay + rapor."""

from pathlib import Path

from tests.helpers import FakeClassifier, make_page_image, make_verdict
from visionguard import config
from visionguard.classifiers import ClassifierError
from visionguard.incident import OPEN, record_failure
from visionguard.pipeline import check_page
from visionguard.report import render_report

PAGE = config.PAGES_BY_NAME["home"]


def sequence(*images):
    """Her çağrıda sıradaki görüntüyü döndüren sahte yakalama fonksiyonu."""
    items = iter(images)
    return lambda: next(items)


def test_identical_page_passes_without_ai(tmp_path):
    fake = FakeClassifier()
    item = check_page(PAGE, make_page_image(), sequence(make_page_image()), fake, tmp_path)
    assert item.decision.rule == "K1" and fake.calls == 0
    assert Path(item.inspection.result.diff_path).exists()


def test_flaky_difference_is_warn_without_ai(tmp_path):
    fake = FakeClassifier()
    broken, clean = make_page_image(with_button=False), make_page_image()
    item = check_page(PAGE, make_page_image(), sequence(broken, clean, broken), fake, tmp_path)
    assert item.inspection.seen == 2
    assert item.decision.rule == "K2" and fake.calls == 0


def test_reproduced_bug_fails_and_opens_incident(tmp_path):
    broken = make_page_image(with_button=False)
    item = check_page(PAGE, make_page_image(), sequence(broken, broken, broken), FakeClassifier(), tmp_path)
    assert item.inspection.seen == 3 and item.inspection.classic == "FAIL"
    assert (item.decision.status, item.decision.rule) == ("FAIL", "K3")
    incidents = []
    incident = record_failure(incidents, item.verdict, item.inspection.result)
    assert incident.state == OPEN and incident.screenshots["diff"].endswith("home_diff.png")


def test_harmless_difference_is_filtered_by_ai(tmp_path):
    shifted = make_page_image(shift=1)
    fake = FakeClassifier(make_verdict(category="rendering_noise", is_bug=False, severity="cosmetic"))
    item = check_page(PAGE, make_page_image(), sequence(shifted, shifted, shifted), fake, tmp_path)
    assert item.inspection.classic == "FAIL"
    assert (item.decision.status, item.decision.rule) == ("PASS", "K4")


def test_provider_error_falls_back_to_rule_based(tmp_path):
    broken = make_page_image(with_button=False)
    fake = FakeClassifier(error=ClassifierError("anahtar yok"))
    item = check_page(PAGE, make_page_image(), sequence(broken, broken, broken), fake, tmp_path)
    assert item.verdict.provider == "rule_based" and "anahtar yok" in item.verdict.note
    assert item.decision.status == "FAIL"


def test_report_for_mixed_run(tmp_path):
    broken = make_page_image(with_button=False)
    results = [
        check_page(
            config.PAGES_BY_NAME["detail"],
            make_page_image(),
            sequence(broken, broken, broken),
            FakeClassifier(),
            tmp_path,
        ),
        check_page(
            config.PAGES_BY_NAME["login"], make_page_image(), sequence(make_page_image()), FakeClassifier(), tmp_path
        ),
    ]
    html = render_report(results, tmp_path, {"name": "t", "browser": "-", "provider": "fake", "scenarios": ""})
    text = html.read_text(encoding="utf-8")
    assert "detail_current.png" in text and "1 PASS, 0 WARN, 1 FAIL" in text
