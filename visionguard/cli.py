"""Komut satırı: baseline, run, approve, evaluate."""

import argparse
import json
import shutil
import sys
from datetime import datetime
from functools import partial

from selenium.common.exceptions import WebDriverException

from visionguard import config
from visionguard.capture import CaptureError, browser, capture_page, set_scenarios
from visionguard.classifiers import PROVIDERS, get_classifier
from visionguard.compare import compare_images, load_image
from visionguard.decision import FAIL, PASS
from visionguard.incident import load_incidents, record_failure, record_pass, save_incidents, to_markdown
from visionguard.pipeline import check_page
from visionguard.report import render_report

INCIDENTS_DIR = config.REPORTS_DIR / "incidents"
INCIDENTS_FILE = INCIDENTS_DIR / "incidents.json"
LATEST_FILE = config.REPORTS_DIR / "latest.json"


def selected_pages(names):
    if not names:
        return config.PAGES
    names = list(dict.fromkeys(names))  # tekrarlanan sayfa bir kez koşar
    unknown = [name for name in names if name not in config.PAGES_BY_NAME]
    if unknown:
        raise SystemExit(f"Bilinmeyen sayfa: {', '.join(unknown)}. Seçenekler: {', '.join(config.PAGES_BY_NAME)}")
    return [config.PAGES_BY_NAME[name] for name in names]


def split_list(text):
    return [item.strip() for item in text.split(",") if item.strip()] if text else []


def apply_scenarios(driver, text):
    unknown = set_scenarios(driver, split_list(text))
    if unknown:
        raise SystemExit(f"Bilinmeyen senaryo: {', '.join(unknown)}. Geçerli adlar /admin/scenarios sayfasındadır.")


def cmd_baseline(args):
    target = config.baseline_dir()
    target.mkdir(parents=True, exist_ok=True)
    with browser(args.headed) as driver:
        set_scenarios(driver, [])
        for page in selected_pages(args.pages):
            first = capture_page(driver, page.name)
            second = capture_page(driver, page.name)
            # Askıya alma kriteri: iki ardışık temiz yakalama farklıysa ortam kararsızdır.
            check = compare_images(page.name, first, second)
            if check.diff_ratio > 0:
                raise SystemExit(
                    f"{page.title}: iki temiz yakalama farklı (%{check.diff_ratio * 100:.3f}). "
                    "Koşu durduruldu; önce ortamı düzeltin."
                )
            first.save(target / f"{page.name}.png")
            print(f"{page.title:<14} baseline kaydedildi: {target / f'{page.name}.png'}")
    return 0


def print_line(item):
    result = item.inspection.result
    repeat = f"{item.inspection.seen}/3 tekrarlandı" if item.inspection.has_diff else "fark yok"
    provider = f", {item.verdict.provider}" if item.verdict else ""
    print(
        f"{item.page.title:<14} SSIM {result.ssim:.4f}  fark %{result.diff_ratio * 100:.3f}  {repeat:<16} "
        f"klasik {item.inspection.classic:<4}  nihai {item.decision.status} ({item.decision.rule}{provider})"
    )


def update_incidents(results, incidents):
    by_page = {}
    for item in results:
        incident = None
        if item.decision.status == FAIL:
            incident = record_failure(incidents, item.verdict, item.inspection.result)
        elif item.decision.status == PASS:
            incident = record_pass(incidents, item.page.name)
        if incident:
            by_page[item.page.name] = incident
            (INCIDENTS_DIR / f"{incident.id}.md").write_text(to_markdown(incident, item.page.title), encoding="utf-8")
    return by_page


def cmd_run(args):
    classifier = get_classifier(args.provider)
    run_dir = config.REPORTS_DIR / f"run-{datetime.now():%Y%m%d-%H%M%S}"
    INCIDENTS_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    with browser(args.headed) as driver:
        if args.scenarios is not None:
            apply_scenarios(driver, args.scenarios)
        browser_version = driver.capabilities.get("browserVersion", "?")
        for page in selected_pages(args.pages):
            baseline_path = config.baseline_dir() / f"{page.name}.png"
            if not baseline_path.exists():
                raise SystemExit(f"Baseline yok: {baseline_path}. Önce 'baseline' komutunu çalıştırın.")
            capture = partial(capture_page, driver, page.name)
            item = check_page(page, load_image(baseline_path), capture, classifier, run_dir)
            print_line(item)
            results.append(item)
    incidents = load_incidents(INCIDENTS_FILE)
    by_page = update_incidents(results, incidents)
    save_incidents(INCIDENTS_FILE, incidents)
    environment = {
        "name": config.environment_name(),
        "browser": f"Chrome {browser_version}",
        "provider": classifier.name,
        "scenarios": args.scenarios,
    }
    report = render_report(results, run_dir, environment, by_page)
    LATEST_FILE.write_text(
        json.dumps(
            {
                "run_dir": str(run_dir),
                "current": {item.page.name: item.inspection.result.current_path for item in results},
                "decisions": {item.page.name: item.decision.status for item in results},
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Rapor: {report}")
    return 1 if any(item.decision.status == FAIL for item in results) else 0


def cmd_approve(args):
    if not LATEST_FILE.exists():
        raise SystemExit("Onaylanacak koşu yok; önce 'run' komutunu çalıştırın.")
    latest = json.loads(LATEST_FILE.read_text(encoding="utf-8"))
    for page in selected_pages(args.pages):
        source = latest["current"].get(page.name)
        if not source:
            raise SystemExit(f"Son koşuda {page.title} sayfası yok.")
        if latest.get("decisions", {}).get(page.name) == FAIL and not args.force:
            raise SystemExit(
                f"{page.title} son koşuda FAIL (gerçek hata). Hata bilerek kabul ediliyorsa --force ile onaylayın."
            )
        target = config.baseline_dir() / f"{page.name}.png"
        shutil.copyfile(source, target)
        print(f"{page.title}: yeni baseline onaylandı ({source} -> {target})")
    return 0


def cmd_evaluate(args):
    from visionguard.evaluate import run_evaluation, summary_table

    providers = list(PROVIDERS) if args.provider == "all" else split_list(args.provider)
    methods, out_dir = run_evaluation(providers, args.headed)
    print(summary_table(methods))
    print(f"Ayrıntılar: {out_dir / 'metrics.md'} ve {config.METRICS_FILE}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="visionguard", description="Yapay zekâ destekli görsel regresyon testi")
    sub = parser.add_subparsers(dest="command", required=True)

    baseline = sub.add_parser("baseline", help="onaylı baseline görüntülerini alır")
    baseline.add_argument("pages", nargs="*", help="sayfalar (boşsa hepsi)")
    baseline.set_defaults(func=cmd_baseline)

    run = sub.add_parser("run", help="karşılaştırır, karar verir, rapor ve olay üretir")
    run.add_argument("--scenarios", help="açılacak senaryolar (virgülle); verilmezse sunucudaki seçim kullanılır")
    run.add_argument("--provider", default=config.AI_PROVIDER, choices=list(PROVIDERS))
    run.add_argument("--pages", type=split_list, help="sayfalar (virgülle)")
    run.set_defaults(func=cmd_run)

    approve = sub.add_parser("approve", help="son koşudaki görüntüyü yeni baseline yapar")
    approve.add_argument("pages", nargs="+")
    approve.add_argument("--force", action="store_true", help="FAIL olan sayfayı da onayla")
    approve.set_defaults(func=cmd_approve)

    evaluate = sub.add_parser("evaluate", help="15 durumu koşar ve metrikleri üretir")
    evaluate.add_argument("--provider", default="all", help="all veya virgüllü liste (gemini,claude,rule_based)")
    evaluate.set_defaults(func=cmd_evaluate)

    for command in (baseline, run, evaluate):
        command.add_argument("--headed", action="store_true", help="tarayıcıyı görünür aç (yalnızca yerelde)")
    return parser


def main(argv=None):
    # Windows konsolunda Türkçe karakterler için.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except CaptureError as error:
        print(f"Ortam sorunu: {error}", file=sys.stderr)
    except WebDriverException as error:
        print(f"Ortam sorunu (Selenium): {error.msg}", file=sys.stderr)
    except ValueError as error:
        print(f"Yapılandırma hatası: {error}", file=sys.stderr)
    # 2: ortam veya yapılandırma sorunu; 1 (görsel FAIL) ile karışmaz.
    return 2
