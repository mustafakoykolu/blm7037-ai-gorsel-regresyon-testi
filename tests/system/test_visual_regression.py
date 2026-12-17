"""Çalışan MiniMarket'e karşı görsel regresyon testleri (veri güdümlü: scenarios.yaml)."""

from functools import partial

import pytest

from visionguard import cli, config
from visionguard.capture import capture_page, set_scenarios
from visionguard.classifiers.rule_based import RuleBasedClassifier
from visionguard.compare import compare_images, load_image
from visionguard.evaluate import load_cases
from visionguard.incident import CLOSED, load_incidents
from visionguard.pipeline import check_page, inspect

pytestmark = pytest.mark.system
CASES = load_cases()


@pytest.fixture(scope="session")
def fresh_baselines(driver):
    """Bu oturumda alınan temiz görüntüler; iki ardışık yakalama aynı olmalı (kararlılık)."""
    set_scenarios(driver, [])
    images = {}
    for page in config.PAGES:
        first = capture_page(driver, page.name)
        second = capture_page(driver, page.name)
        assert compare_images(page.name, first, second).diff_ratio == 0, f"{page.title}: ortam kararsız"
        images[page.name] = first
    return images


@pytest.mark.parametrize("page", config.PAGES, ids=lambda page: page.name)
def test_page_matches_approved_baseline(driver, page, tmp_path):
    path = config.baseline_dir() / f"{page.name}.png"
    if not path.exists():
        pytest.skip(f"{config.environment_name()} ortamı için onaylı baseline yok")
    set_scenarios(driver, [])
    item = check_page(page, load_image(path), partial(capture_page, driver, page.name), RuleBasedClassifier(), tmp_path)
    assert item.decision.status == "PASS", item.decision.reason


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_classic_engine_detects_every_scenario(driver, fresh_baselines, case, tmp_path):
    page = config.PAGES_BY_NAME[case["page"]]
    set_scenarios(driver, [case["scenario"]] if case["scenario"] else [])
    inspection = inspect(page, fresh_baselines[page.name], partial(capture_page, driver, page.name), tmp_path)
    assert inspection.has_diff is (case["scenario"] is not None)
    if inspection.has_diff:
        assert inspection.reproduced, "fark 3/3 tekrarlanmalı"


def test_cli_baseline_run_and_confirmation_test(driver, tmp_path, monkeypatch):
    """baseline -> hatalı run (olay açılır) -> düzeltilmiş run (onay testi olayı kapatır) -> approve."""
    monkeypatch.setattr(config, "baseline_dir", lambda: tmp_path / "baselines")
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(cli, "INCIDENTS_DIR", tmp_path / "reports" / "incidents")
    monkeypatch.setattr(cli, "INCIDENTS_FILE", tmp_path / "reports" / "incidents" / "incidents.json")
    monkeypatch.setattr(cli, "LATEST_FILE", tmp_path / "reports" / "latest.json")

    assert cli.main(["baseline", "detail"]) == 0
    assert cli.main(["run", "--scenarios", "missing_button", "--pages", "detail", "--provider", "rule_based"]) == 1
    incident = load_incidents(cli.INCIDENTS_FILE)[0]
    assert incident.page == "detail" and (cli.INCIDENTS_DIR / f"{incident.id}.md").exists()

    assert cli.main(["run", "--scenarios", "", "--pages", "detail", "--provider", "rule_based"]) == 0
    assert load_incidents(cli.INCIDENTS_FILE)[0].state == CLOSED
    assert list((tmp_path / "reports").glob("run-*/report.html"))
    assert cli.main(["approve", "detail"]) == 0


def test_unknown_scenario_name_is_rejected(driver):
    # Keşifsel testte bulundu: yanlış yazılan senaryo sessizce yok sayılıp sayfa PASS oluyordu.
    with pytest.raises(SystemExit, match="Bilinmeyen senaryo: missing_buton"):
        cli.main(["run", "--scenarios", "missing_buton", "--pages", "detail", "--provider", "rule_based"])
