"""decision.py: karar tablosu (kural başına bir test) ve güven eşiği sınırları."""

import pytest

from tests.helpers import make_verdict
from visionguard.decision import FAIL, PASS, WARN, classic_decision, decide


def test_k1_no_difference_is_pass():
    assert (decide(False).status, decide(False).rule) == (PASS, "K1")


def test_k2_not_reproduced_is_flaky_warn():
    decision = decide(True, reproduced=False)
    assert (decision.status, decision.rule) == (WARN, "K2")


def test_k3_real_bug_is_fail():
    decision = decide(True, True, make_verdict(is_bug=True))
    assert (decision.status, decision.rule) == (FAIL, "K3")


@pytest.mark.parametrize("category", ["dynamic_content", "rendering_noise"])
def test_k4_harmless_difference_is_pass(category):
    decision = decide(True, True, make_verdict(category=category, is_bug=False))
    assert (decision.status, decision.rule) == (PASS, "K4")


def test_k5_intentional_change_waits_for_approval():
    decision = decide(True, True, make_verdict(category="intentional_change", is_bug=False))
    assert (decision.status, decision.rule) == (WARN, "K5")


def test_k6_low_confidence_needs_human_review():
    decision = decide(True, True, make_verdict(is_bug=True, confidence=0.5))
    assert (decision.status, decision.rule) == (WARN, "K6")


@pytest.mark.parametrize(
    ("confidence", "rule"),
    [(0.69, "K6"), (0.70, "K3"), (0.71, "K3")],  # güven eşiği 0,70
)
def test_confidence_threshold_boundaries(confidence, rule):
    assert decide(True, True, make_verdict(confidence=confidence)).rule == rule


def test_low_confidence_harmless_never_passes_silently():
    decision = decide(True, True, make_verdict(category="rendering_noise", is_bug=False, confidence=0.4))
    assert decision.status == WARN


def test_reproduced_difference_requires_verdict():
    with pytest.raises(ValueError):
        decide(True, True, None)


def test_classic_decision():
    assert classic_decision(True) == FAIL
    assert classic_decision(False) == PASS
