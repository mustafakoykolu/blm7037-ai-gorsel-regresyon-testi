"""Metrik hesaplama ve doğru cevap dosyası (scenarios.yaml)."""

import pytest

from demo_app.scenarios import SCENARIOS
from visionguard import config
from visionguard.evaluate import (
    EVAL_END,
    EVAL_START,
    MethodResult,
    MethodRow,
    compute_metrics,
    load_cases,
    metrics_markdown,
    update_metrics_file,
)


def rows(pairs):
    return [MethodRow(f"d{i}", expected, predicted) for i, (expected, predicted) in enumerate(pairs)]


def test_confusion_matrix_and_metrics():
    data = rows([("FAIL", "FAIL"), ("FAIL", "WARN"), ("PASS", "FAIL"), ("PASS", "PASS"), ("WARN", "WARN")])
    m = compute_metrics(data)
    assert (m["tp"], m["fn"], m["fp"], m["tn"]) == (1, 1, 1, 2)
    assert m["accuracy"] == pytest.approx(3 / 5)
    assert m["precision"] == pytest.approx(0.5)
    assert m["recall"] == pytest.approx(0.5)
    assert m["fpr"] == pytest.approx(1 / 3)
    assert m["exact_match"] == pytest.approx(3 / 5)


def test_metrics_without_positives_do_not_divide_by_zero():
    m = compute_metrics(rows([("PASS", "PASS")]))
    assert m["precision"] == 0.0 and m["recall"] == 0.0 and m["avg_latency_ms"] == 0.0


def test_latency_and_cost_only_count_ai_calls():
    data = [
        MethodRow("a", "FAIL", "FAIL", latency_ms=100, cost_usd=0.03, ai_called=True),
        MethodRow("b", "PASS", "PASS"),
        MethodRow("c", "PASS", "PASS", latency_ms=300, cost_usd=0.01, ai_called=True, fallback=True),
    ]
    m = compute_metrics(data)
    assert m["ai_calls"] == 2 and m["fallbacks"] == 1
    assert m["avg_latency_ms"] == pytest.approx(200)
    assert m["total_cost_usd"] == pytest.approx(0.04)


def test_markdown_tables():
    methods = [
        MethodResult("Klasik", rows([("FAIL", "FAIL"), ("PASS", "FAIL")])),
        MethodResult("YZ", rows([("FAIL", "FAIL"), ("PASS", "PASS")])),
    ]
    text = metrics_markdown(methods, "test-ortam")
    assert "| Klasik | 1 | 1 | 0 | 0 |" in text
    assert "FAIL ✗" in text and "test-ortam" in text


def test_update_metrics_file_replaces_only_marked_block(tmp_path):
    path = tmp_path / "metrics.md"
    path.write_text(f"# Başlık\n\n{EVAL_START}\neski\n{EVAL_END}\n\nSon\n", encoding="utf-8")
    update_metrics_file("yeni", path)
    text = path.read_text(encoding="utf-8")
    assert "yeni" in text and "eski" not in text and text.startswith("# Başlık") and "Son" in text


def test_update_metrics_file_creates_block(tmp_path):
    path = tmp_path / "metrics.md"
    update_metrics_file("ilk", path)
    assert EVAL_START in path.read_text(encoding="utf-8")


def test_ground_truth_has_15_cases_and_6_real_bugs():
    cases = load_cases()
    assert len(cases) == 15
    assert sum(case["expected"] == "FAIL" for case in cases) == 6
    assert len({case["id"] for case in cases}) == 15


def test_ground_truth_references_valid_scenarios_and_pages():
    for case in load_cases():
        assert case["page"] in config.PAGES_BY_NAME
        assert case["scenario"] is None or case["scenario"] in SCENARIOS
        assert case["expected"] in {"PASS", "WARN", "FAIL"}
