"""Olay yaşam döngüsü: durum geçişi testi (geçerli ve geçersiz geçişler)."""

import pytest

from tests.helpers import make_verdict
from visionguard.compare import CompareResult
from visionguard.incident import (
    CLOSED,
    OPEN,
    REOPENED,
    Incident,
    InvalidTransition,
    load_incidents,
    record_failure,
    record_pass,
    save_incidents,
    to_markdown,
    transition,
)


def failure(page="detail"):
    return CompareResult(page, 0.98, 0.002, regions=[(1, 2, 3, 4)], current_path="c.png")


def test_first_failure_opens_incident():
    incidents = []
    incident = record_failure(incidents, make_verdict(), failure())
    assert incident.id == "INC-001" and incident.state == OPEN
    assert incident.priority == "P1" and "Sepete ekle" in incident.title


def test_repeated_failure_updates_instead_of_duplicate():
    incidents = []
    record_failure(incidents, make_verdict(), failure())
    incident = record_failure(incidents, make_verdict(severity="major"), failure())
    assert len(incidents) == 1
    assert incident.occurrences == 2 and incident.severity == "major"


def test_different_pages_get_separate_incidents():
    incidents = []
    record_failure(incidents, make_verdict(), failure("detail"))
    record_failure(incidents, make_verdict(), failure("login"))
    assert [i.id for i in incidents] == ["INC-001", "INC-002"]


def test_pass_closes_open_incident_as_confirmation_test():
    incidents = []
    record_failure(incidents, make_verdict(), failure())
    closed = record_pass(incidents, "detail")
    assert closed.state == CLOSED
    assert closed.history[-1]["from"] == OPEN


def test_pass_without_incident_does_nothing():
    assert record_pass([], "detail") is None


def test_failure_after_close_reopens():
    incidents = []
    record_failure(incidents, make_verdict(), failure())
    record_pass(incidents, "detail")
    incident = record_failure(incidents, make_verdict(), failure())
    assert incident.state == REOPENED and len(incidents) == 1


def test_reopened_can_be_closed_again():
    incident = Incident("INC-001", "detail", "t", "minor", state=REOPENED)
    transition(incident, CLOSED)
    assert incident.state == CLOSED


@pytest.mark.parametrize(
    ("start", "target"),
    [(OPEN, REOPENED), (OPEN, OPEN), (CLOSED, CLOSED), (CLOSED, OPEN), (REOPENED, OPEN), (REOPENED, REOPENED)],
)
def test_invalid_transitions_are_rejected(start, target):
    incident = Incident("INC-001", "detail", "t", "minor", state=start)
    with pytest.raises(InvalidTransition):
        transition(incident, target)
    assert incident.state == start


def test_save_and_load_roundtrip(tmp_path):
    incidents = []
    record_failure(incidents, make_verdict(), failure())
    path = tmp_path / "incidents.json"
    save_incidents(path, incidents)
    loaded = load_incidents(path)
    assert loaded[0].id == "INC-001" and loaded[0].history == incidents[0].history
    assert load_incidents(tmp_path / "yok.json") == []


def test_markdown_contains_incident_report_fields():
    incidents = []
    incident = record_failure(incidents, make_verdict(), failure())
    text = to_markdown(incident, "Ürün detayı")
    for field in ("Beklenen sonuç", "Gerçekleşen sonuç", "Kritik", "P1", "3/3", "Durum geçmişi"):
        assert field in text
