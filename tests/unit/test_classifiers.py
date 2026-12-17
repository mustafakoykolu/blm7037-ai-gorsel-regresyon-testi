"""Sınıflandırıcılar: sahte API istemcileriyle (gerçek istek atılmaz)."""

from types import SimpleNamespace

import anthropic
import pytest
from google.genai import errors

from tests.helpers import FakeClassifier, make_page_image
from visionguard import config
from visionguard.classifiers import classify_with_fallback, get_classifier
from visionguard.classifiers.base import ClassifierError, VerdictSchema, build_prompt
from visionguard.classifiers.claude import ClaudeClassifier, cost_of
from visionguard.classifiers.gemini import GeminiClassifier
from visionguard.classifiers.rule_based import RuleBasedClassifier
from visionguard.compare import compare_images

PAGE = config.PAGES_BY_NAME["detail"]
ANSWER = VerdictSchema(
    category="missing_element",
    is_bug=True,
    severity="critical",
    confidence=0.93,
    affected_area="Ürün detayı, sağ sütun",
    explanation_tr="Sepete ekle butonu görünmüyor.",
    suggested_title="Sepete ekle butonu kayboldu",
)


@pytest.fixture
def result(tmp_path):
    baseline, current = make_page_image(), make_page_image(with_button=False)
    result = compare_images("detail", baseline, current)
    for name, image in (("baseline", baseline), ("current", current), ("diff", current)):
        path = tmp_path / f"{name}.png"
        image.save(path)
        setattr(result, f"{name}_path", str(path))
    return result


class FakeMessages:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.kwargs = response, error, None

    def parse(self, **kwargs):
        self.kwargs = kwargs
        if self.error:
            raise self.error
        return self.response


def claude_response(stop_reason="end_turn", parsed=ANSWER, model="claude-opus-5-5"):
    usage = SimpleNamespace(input_tokens=5000, output_tokens=300)
    return SimpleNamespace(stop_reason=stop_reason, parsed_output=parsed, model=model, usage=usage)


def claude_with(response=None, error=None, model=None):
    messages = FakeMessages(response, error)
    return ClaudeClassifier(client=SimpleNamespace(messages=messages), model=model), messages


def test_claude_returns_verdict_with_cost(result):
    classifier, messages = claude_with(claude_response())
    verdict = classifier.classify(result, PAGE)
    assert verdict.category == "missing_element" and verdict.is_bug
    assert verdict.provider == "claude:claude-opus-5-5"
    assert verdict.cost_usd == pytest.approx((5000 * 4 + 300 * 20) / 1_000_000)
    assert messages.kwargs["output_format"] is VerdictSchema
    images = [block for block in messages.kwargs["messages"][0]["content"] if block["type"] == "image"]
    assert len(images) == 3


def test_claude_requests_server_side_fallback_only_where_supported(result):
    classifier, messages = claude_with(claude_response())
    classifier.classify(result, PAGE)
    assert messages.kwargs["extra_body"] == {"fallbacks": "default"}
    haiku, haiku_messages = claude_with(claude_response(model="claude-haiku-5-5"), model="claude-haiku-5-5")
    haiku.classify(result, PAGE)
    assert "extra_body" not in haiku_messages.kwargs


def test_claude_refusal_raises(result):
    classifier, _ = claude_with(claude_response(stop_reason="refusal", parsed=None))
    with pytest.raises(ClassifierError, match="reddetti"):
        classifier.classify(result, PAGE)


def test_claude_missing_json_raises(result):
    classifier, _ = claude_with(claude_response(stop_reason="max_tokens", parsed=None))
    with pytest.raises(ClassifierError, match="JSON"):
        classifier.classify(result, PAGE)


def test_claude_client_error_raises(result):
    classifier, _ = claude_with(error=anthropic.AnthropicError("anahtar yok"))
    with pytest.raises(ClassifierError):
        classifier.classify(result, PAGE)


def test_claude_cost_for_unknown_model_uses_default_price():
    usage = SimpleNamespace(input_tokens=1_000_000, output_tokens=0)
    assert cost_of(usage, "claude-unknown") == pytest.approx(4.0)
    assert cost_of(usage, "claude-haiku-5-5") == pytest.approx(0.10)


class FakeModels:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.kwargs = response, error, None

    def generate_content(self, **kwargs):
        self.kwargs = kwargs
        if self.error:
            raise self.error
        return self.response


def test_gemini_returns_verdict(result):
    models = FakeModels(SimpleNamespace(parsed=ANSWER))
    verdict = GeminiClassifier(client=SimpleNamespace(models=models), model="gemini-test").classify(result, PAGE)
    assert verdict.provider == "gemini:gemini-test"
    assert verdict.cost_usd == 0.0
    assert models.kwargs["config"].response_schema is VerdictSchema


def test_gemini_invalid_answer_raises(result):
    models = FakeModels(SimpleNamespace(parsed=None))
    with pytest.raises(ClassifierError):
        GeminiClassifier(client=SimpleNamespace(models=models)).classify(result, PAGE)


def test_gemini_quota_error_raises(result):
    error = errors.ClientError(429, {"error": {"message": "kota doldu", "status": "RESOURCE_EXHAUSTED"}})
    models = FakeModels(error=error)
    with pytest.raises(ClassifierError, match="429"):
        GeminiClassifier(client=SimpleNamespace(models=models)).classify(result, PAGE)


def test_gemini_without_key_raises(result, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ClassifierError, match="GEMINI_API_KEY"):
        GeminiClassifier().classify(result, PAGE)


def test_fallback_to_rule_based_on_error(result):
    verdict = classify_with_fallback(FakeClassifier(error=ClassifierError("zaman aşımı")), result, PAGE)
    assert verdict.provider == "rule_based"
    assert "zaman aşımı" in verdict.note


def test_no_fallback_when_provider_answers(result):
    fake = FakeClassifier()
    assert classify_with_fallback(fake, result, PAGE).provider == "fake"
    assert fake.calls == 1


def test_get_classifier():
    assert isinstance(get_classifier("rule_based"), RuleBasedClassifier)
    with pytest.raises(ValueError, match="Bilinmeyen"):
        get_classifier("gpt")


def test_prompt_contains_page_and_measurements(result):
    prompt = build_prompt(result, PAGE)
    assert PAGE.title in prompt and "SSIM" in prompt and "intentional_change" in prompt


def test_claude_without_credentials_raises_classifier_error(result):
    # Keşifsel testte bulundu: SDK kimlik bilgisi yoksa TypeError fırlatıyordu ve yedeğe düşülmüyordu.
    error = TypeError('"Could not resolve authentication method. Expected one of api_key, auth_token..."')
    classifier, _ = claude_with(error=error)
    with pytest.raises(ClassifierError, match="kimlik bilgisi"):
        classifier.classify(result, PAGE)
    assert classify_with_fallback(classifier, result, PAGE).provider == "rule_based"


def test_claude_other_type_errors_are_not_hidden(result):
    classifier, _ = claude_with(error=TypeError("beklenmeyen argüman"))
    with pytest.raises(TypeError):
        classifier.classify(result, PAGE)
