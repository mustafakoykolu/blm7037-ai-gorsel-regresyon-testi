"""HTML rapor: klasik ve nihai karar yan yana, önce/sonra kaydırıcısı."""

from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES = Path(__file__).parent / "templates"


def file_name(path):
    return Path(path).name if path else ""


def row_of(page_result, incidents_by_page):
    inspection = page_result.inspection
    result = inspection.result
    verdict = page_result.verdict
    return {
        "page": page_result.page,
        "classic": inspection.classic,
        "final": page_result.decision.status,
        "rule": page_result.decision.rule,
        "reason": page_result.decision.reason,
        "ssim": result.ssim,
        "diff_percent": result.diff_ratio * 100,
        "regions": len(result.regions),
        "seen": inspection.seen,
        "has_diff": inspection.has_diff,
        "verdict": verdict,
        "baseline": file_name(result.baseline_path),
        "current": file_name(result.current_path),
        "diff": file_name(result.diff_path),
        "incident": incidents_by_page.get(page_result.page.name),
    }


def render_report(page_results, out_dir, environment, incidents_by_page=None):
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html", "j2"]))
    rows = [row_of(item, incidents_by_page or {}) for item in page_results]
    html = env.get_template("report.html.j2").render(
        rows=rows,
        environment=environment,
        created=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        counts={status: sum(row["final"] == status for row in rows) for status in ("PASS", "WARN", "FAIL")},
    )
    path = Path(out_dir) / "report.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return path
