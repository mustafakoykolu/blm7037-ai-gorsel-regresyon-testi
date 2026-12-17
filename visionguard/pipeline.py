"""Bir sayfanın kontrolü: yakala, karşılaştır, 3 kez tekrar et, YZ'ye sor, karar ver."""

from dataclasses import dataclass
from pathlib import Path

from visionguard import config
from visionguard.classifiers import classify_with_fallback
from visionguard.compare import compare_images, draw_regions, is_different
from visionguard.decision import classic_decision, decide


@dataclass
class Inspection:
    """Klasik aşamanın çıktısı; birden fazla sağlayıcı aynı yakalamayı kullanabilir."""

    page: config.Page
    result: object  # CompareResult
    has_diff: bool
    seen: int  # farkın görüldüğü deneme sayısı

    @property
    def reproduced(self):
        return self.seen == config.REPEAT_COUNT

    @property
    def classic(self):
        return classic_decision(self.has_diff)


@dataclass
class PageResult:
    inspection: Inspection
    verdict: object  # Verdict veya None
    decision: object  # Decision

    @property
    def page(self):
        return self.inspection.page


def differs(page, baseline, current):
    result = compare_images(page.name, baseline, current)
    return result, is_different(result.ssim, result.diff_ratio, page.ssim_threshold, page.diff_ratio_threshold)


def save_images(result, baseline, current, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "baseline_path": out_dir / f"{result.page}_baseline.png",
        "current_path": out_dir / f"{result.page}_current.png",
        "diff_path": out_dir / f"{result.page}_diff.png",
    }
    baseline.save(paths["baseline_path"])
    current.save(paths["current_path"])
    draw_regions(current, result.regions).save(paths["diff_path"])
    for name, path in paths.items():
        setattr(result, name, str(path))


def inspect(page, baseline, capture, out_dir):
    """Klasik tespit. Fark varsa sayfa iki kez daha yakalanır (semptomu üç kez üret)."""
    current = capture()
    result, has_diff = differs(page, baseline, current)
    save_images(result, baseline, current, out_dir)
    seen = 0
    if has_diff:
        seen = 1 + sum(differs(page, baseline, capture())[1] for _ in range(config.REPEAT_COUNT - 1))
    return Inspection(page, result, has_diff, seen)


def judge(inspection, classifier):
    """Yalnızca 3/3 tekrarlanan farklar yapay zekâya gider."""
    verdict = None
    if inspection.has_diff and inspection.reproduced:
        verdict = classify_with_fallback(classifier, inspection.result, inspection.page)
    decision = decide(inspection.has_diff, inspection.reproduced, verdict)
    return PageResult(inspection, verdict, decision)


def check_page(page, baseline, capture, classifier, out_dir):
    return judge(inspect(page, baseline, capture, out_dir), classifier)
