"""Nihai karar: altı kurallı karar tablosu (K1-K6)."""

from dataclasses import dataclass

from visionguard import config

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"

# YZ sınıfı -> (sonuç, kural, gerekçe); güven eşiği aşıldığında geçerlidir.
AI_RULES = {
    "bug": (FAIL, "K3", "Gerçek hata; olay raporu açıldı."),
    "harmless": (PASS, "K4", "Zararsız fark; yanlış alarm elendi."),
    "intentional": (WARN, "K5", "Kasıtlı değişiklik; baseline onayı bekliyor."),
}


@dataclass
class Decision:
    status: str
    rule: str
    reason: str


def classic_decision(has_diff):
    """Klasik yöntemin tek başına vereceği karar: her fark başarısızlıktır."""
    return FAIL if has_diff else PASS


def decide(has_diff, reproduced=False, verdict=None, threshold=config.CONFIDENCE_THRESHOLD):
    if not has_diff:
        return Decision(PASS, "K1", "Baseline ile aynı.")
    if not reproduced:
        return Decision(WARN, "K2", "Fark 3 denemenin hepsinde görülmedi; kararsız (flaky) test.")
    if verdict is None:
        raise ValueError("Tekrarlanan fark için yapay zekâ kararı gerekli.")
    if verdict.confidence < threshold:
        return Decision(WARN, "K6", f"YZ güveni düşük ({verdict.confidence:.2f}); insan incelemesi gerekli.")
    status, rule, reason = AI_RULES[verdict.kind]
    return Decision(status, rule, reason)
