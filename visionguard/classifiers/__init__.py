"""Sağlayıcı seçimi ve kural tabanlı yedeğe düşme."""

from visionguard.classifiers.base import Classifier, ClassifierError, Verdict
from visionguard.classifiers.claude import ClaudeClassifier
from visionguard.classifiers.gemini import GeminiClassifier
from visionguard.classifiers.rule_based import RuleBasedClassifier

PROVIDERS = {
    "gemini": GeminiClassifier,
    "claude": ClaudeClassifier,
    "rule_based": RuleBasedClassifier,
}


def get_classifier(provider):
    if provider not in PROVIDERS:
        raise ValueError(f"Bilinmeyen sağlayıcı: {provider}. Seçenekler: {', '.join(PROVIDERS)}")
    return PROVIDERS[provider]()


def classify_with_fallback(classifier, result, page):
    """Sağlayıcı hata verirse kural tabanlı sınıflandırıcıya düşer; raporda nedeni yazar."""
    try:
        return classifier.classify(result, page)
    except ClassifierError as error:
        verdict = RuleBasedClassifier().classify(result, page)
        verdict.note = f"{classifier.name} kullanılamadı ({error}); kural tabanlı yedek karar verdi."
        return verdict


__all__ = [
    "Classifier",
    "ClassifierError",
    "Verdict",
    "PROVIDERS",
    "get_classifier",
    "classify_with_fallback",
]
