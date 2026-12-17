"""Claude görü modeliyle sınıflandırma (anthropic SDK, yapılandırılmış çıktı)."""

import os
import time

import anthropic

from visionguard.classifiers.base import (
    Classifier,
    ClassifierError,
    Verdict,
    VerdictSchema,
    build_prompt,
    image_base64,
)

DEFAULT_MODEL = "claude-opus-5-5"
# Milyon token başına (girdi, çıktı) dolar.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}
# Güvenlik sınıflandırıcısı reddederse API isteği uygun bir modelde yeniden koşar.
SERVER_FALLBACK_MODELS = {"claude-opus-5-5", "claude-sonnet-5-5"}


def image_block(path):
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_base64(path)}}


def build_content(result, page):
    return [
        {"type": "text", "text": "1. Baseline:"},
        image_block(result.baseline_path),
        {"type": "text", "text": "2. Güncel:"},
        image_block(result.current_path),
        {"type": "text", "text": "3. Fark:"},
        image_block(result.diff_path),
        {"type": "text", "text": build_prompt(result, page)},
    ]


def cost_of(usage, model):
    input_price, output_price = PRICES.get(model, PRICES[DEFAULT_MODEL])
    return (usage.input_tokens * input_price + usage.output_tokens * output_price) / 1_000_000


class ClaudeClassifier(Classifier):
    name = "claude"

    def __init__(self, client=None, model=None):
        self.client = client
        self.model = model or os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL)

    def get_client(self):
        if self.client is None:
            self.client = anthropic.Anthropic(timeout=90.0)
        return self.client

    def request_options(self):
        if self.model not in SERVER_FALLBACK_MODELS:
            return {}
        return {
            "extra_headers": {"anthropic-beta": "server-side-fallback-2026-07-01"},
            "extra_body": {"fallbacks": "default"},
        }

    def send(self, result, page):
        try:
            return self.get_client().messages.parse(
                model=self.model,
                max_tokens=16000,
                messages=[{"role": "user", "content": build_content(result, page)}],
                output_format=VerdictSchema,
                **self.request_options(),
            )
        except anthropic.RateLimitError as error:
            raise ClassifierError("Claude kotası doldu (429)") from error
        except anthropic.APIStatusError as error:
            raise ClassifierError(f"Claude API hatası ({error.status_code}): {error.message}") from error
        except anthropic.APIConnectionError as error:
            raise ClassifierError("Claude API'ye bağlanılamadı veya zaman aşımı") from error
        except anthropic.AnthropicError as error:
            raise ClassifierError(f"Claude istemcisi kullanılamıyor: {error}") from error
        except TypeError as error:
            # SDK kimlik bilgisi (anahtar, token veya profil) bulamazsa TypeError fırlatır.
            if "authentication" not in str(error):
                raise
            raise ClassifierError("Claude kimlik bilgisi bulunamadı (ANTHROPIC_API_KEY tanımlı değil)") from error

    def classify(self, result, page):
        start = time.perf_counter()
        response = self.send(result, page)
        if response.stop_reason == "refusal":
            raise ClassifierError("Claude isteği yanıtlamayı reddetti")
        if response.parsed_output is None:
            raise ClassifierError(f"Claude geçerli JSON döndürmedi (stop_reason={response.stop_reason})")
        return Verdict.from_schema(
            response.parsed_output,
            provider=f"{self.name}:{response.model}",
            latency_ms=(time.perf_counter() - start) * 1000,
            cost_usd=cost_of(response.usage, response.model),
        )
