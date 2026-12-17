"""HTML rapor üretimi."""

from tests.helpers import make_verdict
from visionguard import config
from visionguard.compare import CompareResult
from visionguard.decision import decide
from visionguard.incident import Incident
from visionguard.pipeline import Inspection, PageResult


def page_result(name, has_diff, verdict=None):
    result = CompareResult(
        name,
        0.97 if has_diff else 1.0,
        0.01 if has_diff else 0.0,
        regions=[(0, 0, 5, 5)] if has_diff else [],
        baseline_path=f"/x/{name}_baseline.png",
        current_path=f"/x/{name}_current.png",
        diff_path=f"/x/{name}_diff.png",
    )
    inspection = Inspection(config.PAGES_BY_NAME[name], result, has_diff, 3 if has_diff else 0)
    return PageResult(inspection, verdict, decide(has_diff, has_diff, verdict))


def test_report_shows_classic_and_final_decisions(tmp_path):
    from visionguard.report import render_report

    verdict = make_verdict()
    verdict.note = "gemini kullanılamadı"
    results = [page_result("detail", True, verdict), page_result("login", False)]
    incident = Incident("INC-001", "detail", "Sepete ekle kayboldu", "critical")
    path = render_report(
        results,
        tmp_path,
        {"name": "test", "browser": "Chrome", "provider": "fake", "scenarios": "missing_button"},
        {"detail": incident},
    )
    html = path.read_text(encoding="utf-8")
    assert "Klasik karar" in html and "Nihai karar" in html
    assert 'type="range"' in html and "detail_baseline.png" in html
    assert "INC-001" in html and "gemini kullanılamadı" in html
    assert "1 PASS, 0 WARN, 1 FAIL" in html
    assert 'id="login"' not in html  # farksız sayfa için kaydırıcı bölümü yok
