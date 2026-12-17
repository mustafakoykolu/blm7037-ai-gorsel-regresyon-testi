"""Değerlendirme: 15 durumu klasik yöntem ve her sağlayıcıyla koşar, metrikleri yazar."""

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from functools import partial

import yaml

from visionguard import config
from visionguard.decision import FAIL

EVAL_START = "<!-- EVAL:START -->"
EVAL_END = "<!-- EVAL:END -->"


@dataclass
class MethodRow:
    case_id: str
    expected: str
    predicted: str
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    ai_called: bool = False
    fallback: bool = False
    detail: str = ""


@dataclass
class MethodResult:
    name: str
    rows: list = field(default_factory=list)


def load_cases(path=config.SCENARIOS_FILE):
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)["cases"]


def ratio(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def confusion(rows):
    """Pozitif sınıf gerçek hatadır: doğru cevap FAIL, tahmin FAIL. (TP, FP, FN, TN) döner."""
    counts = Counter((row.expected == FAIL, row.predicted == FAIL) for row in rows)
    return counts[True, True], counts[False, True], counts[True, False], counts[False, False]


def compute_metrics(rows):
    tp, fp, fn, tn = confusion(rows)
    calls = [r for r in rows if r.ai_called]
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "accuracy": ratio(tp + tn, len(rows)),
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
        "fpr": ratio(fp, fp + tn),
        "exact_match": ratio(sum(r.expected == r.predicted for r in rows), len(rows)),
        "ai_calls": len(calls),
        "fallbacks": sum(r.fallback for r in rows),
        "avg_latency_ms": ratio(sum(r.latency_ms for r in calls), len(calls)),
        "total_cost_usd": sum(r.cost_usd for r in rows),
    }


def summary_table(methods):
    lines = [
        "| Yöntem | TP | FP | TN | FN | Doğruluk | Kesinlik | Duyarlılık | Yanlış alarm oranı "
        "| Beklenen kararla eşleşme | YZ çağrısı | Yedeğe düşme | Ort. gecikme (ms) | Toplam maliyet ($) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for method in methods:
        m = compute_metrics(method.rows)
        lines.append(
            f"| {method.name} | {m['tp']} | {m['fp']} | {m['tn']} | {m['fn']} | {m['accuracy']:.2f} "
            f"| {m['precision']:.2f} | {m['recall']:.2f} | {m['fpr']:.2f} | {m['exact_match']:.2f} "
            f"| {m['ai_calls']} | {m['fallbacks']} | {m['avg_latency_ms']:.0f} | {m['total_cost_usd']:.4f} |"
        )
    return "\n".join(lines)


def case_table(methods):
    header = "| Durum | Doğru cevap | " + " | ".join(m.name for m in methods) + " |"
    lines = [header, "| --- | --- | " + " | ".join("---" for _ in methods) + " |"]
    for index, row in enumerate(methods[0].rows):
        cells = []
        for method in methods:
            item = method.rows[index]
            mark = "" if item.predicted == item.expected else " ✗"
            cells.append(f"{item.predicted}{mark}")
        lines.append(f"| `{row.case_id}` | {row.expected} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def metrics_markdown(methods, environment):
    created = datetime.now().strftime("%Y-%m-%d %H:%M")
    return (
        f"Son koşu: {created} · Ortam: {environment}\n\n"
        "### Karışıklık matrisi ve metrikler\n\n"
        f"{summary_table(methods)}\n\n"
        "### Durum bazında kararlar (✗: doğru cevaptan farklı)\n\n"
        f"{case_table(methods)}\n"
    )


def update_metrics_file(markdown, path=config.METRICS_FILE):
    """docs/metrics.md içindeki işaretli bölümü yeni sonuçla değiştirir."""
    text = path.read_text(encoding="utf-8") if path.exists() else f"{EVAL_START}\n{EVAL_END}\n"
    pattern = re.compile(re.escape(EVAL_START) + ".*?" + re.escape(EVAL_END), re.DOTALL)
    block = f"{EVAL_START}\n{markdown}\n{EVAL_END}"
    if pattern.search(text):
        text = pattern.sub(lambda _: block, text)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    path.write_text(text, encoding="utf-8")


def method_row(case, page_result):
    verdict = page_result.verdict
    return MethodRow(
        case_id=case["id"],
        expected=case["expected"],
        predicted=page_result.decision.status,
        latency_ms=verdict.latency_ms if verdict else 0.0,
        cost_usd=verdict.cost_usd if verdict else 0.0,
        ai_called=verdict is not None,
        fallback=bool(verdict and verdict.note),
        detail=page_result.decision.rule,
    )


def run_evaluation(providers, headed=False):
    """Her durumu bir kez yakalar; aynı yakalamayı klasik yöntem ve her sağlayıcı değerlendirir."""
    from visionguard.capture import browser, capture_page, set_scenarios
    from visionguard.classifiers import get_classifier
    from visionguard.compare import load_image
    from visionguard.pipeline import inspect, judge

    classifiers = [get_classifier(name) for name in providers]
    classic = MethodResult("Klasik (piksel + SSIM)")
    ai_methods = [MethodResult(f"YZ: {c.name}") for c in classifiers]
    out_dir = config.REPORTS_DIR / f"eval-{datetime.now():%Y%m%d-%H%M%S}"
    with browser(headed) as driver:
        for case in load_cases():
            page = config.PAGES_BY_NAME[case["page"]]
            set_scenarios(driver, [case["scenario"]] if case["scenario"] else [])
            baseline = load_image(config.baseline_dir() / f"{page.name}.png")
            inspection = inspect(page, baseline, partial(capture_page, driver, page.name), out_dir / case["id"])
            classic.rows.append(MethodRow(case["id"], case["expected"], inspection.classic))
            for classifier, method in zip(classifiers, ai_methods, strict=True):
                method.rows.append(method_row(case, judge(inspection, classifier)))
            print(
                f"{case['id']:<18} beklenen {case['expected']:<4}  klasik {inspection.classic:<4}  "
                + "  ".join(f"{m.name} {m.rows[-1].predicted}" for m in ai_methods)
            )
        set_scenarios(driver, [])
    methods = [classic, *ai_methods]
    markdown = metrics_markdown(methods, config.environment_name())
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.md").write_text(markdown, encoding="utf-8")
    update_metrics_file(markdown)
    return methods, out_dir
