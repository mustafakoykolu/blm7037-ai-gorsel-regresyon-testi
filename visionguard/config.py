"""Eşikler, sayfalar ve ortam ayarları."""

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env_file(path=ROOT / ".env"):
    """.env dosyasındaki ANAHTAR=değer satırlarını, ortamda tanımlı değilse yükler."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep and not line.lstrip().startswith("#"):
            os.environ.setdefault(key.strip(), value.strip())


load_env_file()

SSIM_THRESHOLD = 0.995
DIFF_RATIO_THRESHOLD = 0.0001  # %0,01
CONFIDENCE_THRESHOLD = 0.70
PIXEL_TOLERANCE = 16  # 0-255; altındaki kanal farkları değişmiş sayılmaz
MIN_REGION_AREA = 20  # px²; daha küçük kutular gürültü sayılır
REPEAT_COUNT = 3

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 1024
WAIT_TIMEOUT = 10
MASK_SELECTORS = ["#footer-clock"]
MASK_COLOR = (128, 128, 128)

APP_URL = os.environ.get("APP_URL", "http://localhost:5000").rstrip("/")
SELENIUM_URL = os.environ.get("SELENIUM_URL", "")
AI_PROVIDER = os.environ.get("AI_PROVIDER", "rule_based")

REPORTS_DIR = ROOT / "reports"
SCENARIOS_FILE = ROOT / "scenarios.yaml"
METRICS_FILE = ROOT / "docs" / "metrics.md"


@dataclass(frozen=True)
class Page:
    name: str
    title: str
    description: str
    ssim_threshold: float = SSIM_THRESHOLD
    diff_ratio_threshold: float = DIFF_RATIO_THRESHOLD


# Risk temelli sıra: en riskli sayfa (ürün detayı) önce ve en sıkı eşikle.
PAGES = [
    Page(
        "detail",
        "Ürün detayı",
        "Ürün görseli, adı, açıklaması, fiyatı ve 'Sepete ekle' butonu olan ürün detay sayfası.",
        ssim_threshold=0.997,
        diff_ratio_threshold=0.00005,
    ),
    Page(
        "home",
        "Ana sayfa",
        "Üst menü, kampanya banner'ı, canlı sipariş sayacı ve öne çıkan 3 üründen oluşan ana sayfa.",
    ),
    Page("products", "Ürün listesi", "Kategori filtresi ve fiyatlarıyla 8 ürünlük kart grid'i olan ürün listesi."),
    Page("login", "Giriş", "E-posta ve şifre formu; hatalı girişten sonra kırmızı hata mesajı gösterilir."),
]
PAGES_BY_NAME = {page.name: page for page in PAGES}


def environment_name():
    """Baseline klasörünün adı: hangi ortamda üretildiği klasörden anlaşılır."""
    browser = "docker-chrome" if SELENIUM_URL else "local-chrome"
    return f"{browser}-{WINDOW_WIDTH}x{WINDOW_HEIGHT}"


def baseline_dir():
    return ROOT / "baselines" / environment_name()
