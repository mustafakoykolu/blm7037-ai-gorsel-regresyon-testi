"""Gemini görü modeliyle sınıflandırma (google-genai, JSON şeması)."""

import os
import time

from visionguard.classifiers.base import (
    Classifier,
    ClassifierError,
    Verdict,
    VerdictSchema,
    build_prompt,
    image_bytes,
)

DEFAULT_MODEL = "gemini-flash-latest"


class GeminiClassifier(Classifier):
    name = "gemini"

    def __init__(self, client=None, model=None):
        self.client = client
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)

    def get_client(self):
        if self.client is None:
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                raise ClassifierError("GEMINI_API_KEY tanımlı değil")
            from google import genai

            self.client = genai.Client(api_key=api_key)
        return self.client

    def classify(self, result, page):
        from google.genai import errors, types

        client = self.get_client()
        start = time.perf_counter()
        contents = [
            "1. Baseline:",
            types.Part.from_bytes(data=image_bytes(result.baseline_path), mime_type="image/png"),
            "2. Güncel:",
            types.Part.from_bytes(data=image_bytes(result.current_path), mime_type="image/png"),
            "3. Fark:",
            types.Part.from_bytes(data=image_bytes(result.diff_path), mime_type="image/png"),
            build_prompt(result, page),
        ]
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=VerdictSchema,
        )
        try:
            response = client.models.generate_content(model=self.model, contents=contents, config=config)
        except errors.APIError as error:
            raise ClassifierError(f"Gemini API hatası ({error.code}): {error.message}") from error
        except OSError as error:
            raise ClassifierError(f"Gemini API'ye bağlanılamadı: {error}") from error

        if not isinstance(response.parsed, VerdictSchema):
            raise ClassifierError("Gemini geçerli JSON döndürmedi veya yanıtı reddetti")
        # Ücretsiz katmanda maliyet sıfırdır.
        return Verdict.from_schema(
            response.parsed,
            provider=f"{self.name}:{self.model}",
            latency_ms=(time.perf_counter() - start) * 1000,
        )
