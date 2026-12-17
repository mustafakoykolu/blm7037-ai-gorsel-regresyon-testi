"""Sınıflandırıcıların ortak arayüzü, çıktı şeması ve prompt."""

import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

Category = Literal[
    "layout_shift",
    "overlap",
    "color_contrast",
    "missing_element",
    "text_overflow",
    "dynamic_content",
    "rendering_noise",
    "intentional_change",
]
Severity = Literal["critical", "major", "minor", "cosmetic"]

HARMLESS_CATEGORIES = {"dynamic_content", "rendering_noise"}


class VerdictSchema(BaseModel):
    """Modelin dönmek zorunda olduğu JSON (Claude ve Gemini aynı şemayı kullanır)."""

    category: Category
    is_bug: bool
    severity: Severity
    confidence: float = Field(ge=0.0, le=1.0)
    affected_area: str
    explanation_tr: str
    suggested_title: str


@dataclass
class Verdict:
    category: str
    is_bug: bool
    severity: str
    confidence: float
    affected_area: str
    explanation_tr: str
    suggested_title: str
    provider: str = ""
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    note: str = ""

    @property
    def kind(self):
        """Karar tablosundaki sınıf: bug, harmless veya intentional."""
        if self.is_bug:
            return "bug"
        if self.category == "intentional_change":
            return "intentional"
        return "harmless"

    @classmethod
    def from_schema(cls, answer, provider, latency_ms=0.0, cost_usd=0.0):
        return cls(**answer.model_dump(), provider=provider, latency_ms=latency_ms, cost_usd=cost_usd)


class ClassifierError(Exception):
    """Sağlayıcı cevap veremedi (anahtar yok, zaman aşımı, kota, red)."""


PROMPT = """Sen bir web uygulaması için görsel regresyon testi uzmanısın.
Sana üç görüntü veriliyor:
1. Baseline: onaylanmış, doğru kabul edilen ekran görüntüsü.
2. Güncel: yeni sürümün ekran görüntüsü.
3. Fark: güncel görüntü üstünde, klasik karşılaştırmanın bulduğu değişen bölgeler kırmızı kutuyla işaretli.

Sayfa: {title}. {description}
Ölçümler: SSIM = {ssim:.4f}, değişen piksel oranı = %{ratio:.3f}, fark kutusu sayısı = {regions}.
Gri dolu kutular bilerek maskelenmiş dinamik alanlardır, onları yok say.

Farkı şu sınıflardan birine koy:
- Gerçek hata (is_bug = true): layout_shift (öğe belirgin biçimde, örneğin 10 px veya daha fazla kaymış),
  overlap (öğeler üst üste binmiş), color_contrast (metin okunmaz hâle gelmiş),
  missing_element (buton, metin gibi bir öğe kaybolmuş), text_overflow (metin kutusundan taşmış).
  Yazı tipinin beklenmedik biçimde değişmesi de gerçek hatadır; en yakın sınıfı seç.
- Zararsız fark (is_bug = false): dynamic_content (sayaç, saat, tarih gibi doğası gereği değişen veri),
  rendering_noise (tüm içeriğin 1-2 px kayması, yazı yumuşatma farkları; insan gözü fark etmez).
- Kasıtlı değişiklik (is_bug = false): intentional_change (tutarlı bir tema rengi değişimi veya
  kampanya metninin güncellenmesi gibi, tasarımın bilerek değiştirildiği izlenimi veren düzgün değişiklik).

Önem derecesi: critical (kullanıcı işini yapamaz), major (önemli işlev veya okunabilirlik bozuk),
minor (küçük görsel bozukluk), cosmetic (yalnızca estetik). Zararsız ve kasıtlı farklar için cosmetic kullan.
Emin değilsen confidence değerini düşük ver; düşük güvenli cevaplar insana sorulur.
explanation_tr ve suggested_title Türkçe olsun; affected_area sayfadaki yeri kısaca anlatsın."""


def build_prompt(result, page):
    return PROMPT.format(
        title=page.title,
        description=page.description,
        ssim=result.ssim,
        ratio=result.diff_ratio * 100,
        regions=len(result.regions),
    )


def image_bytes(path):
    return Path(path).read_bytes()


def image_base64(path):
    return base64.standard_b64encode(image_bytes(path)).decode("ascii")


class Classifier:
    """Tüm sağlayıcılar bu arayüzü uygular."""

    name = "base"

    def classify(self, result, page):
        """CompareResult ve sayfa bilgisinden bir Verdict üretir."""
        raise NotImplementedError
