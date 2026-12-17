"""Olay raporları ve yaşam döngüsü: Açık -> Kapalı -> Yeniden açık -> Kapalı."""

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

OPEN, CLOSED, REOPENED = "Açık", "Kapalı", "Yeniden açık"
ACTIVE_STATES = {OPEN, REOPENED}
VALID_TRANSITIONS = {
    (OPEN, CLOSED),
    (CLOSED, REOPENED),
    (REOPENED, CLOSED),
}
PRIORITY = {"critical": "P1", "major": "P2", "minor": "P3", "cosmetic": "P4"}
SEVERITY_TR = {"critical": "Kritik", "major": "Büyük", "minor": "Küçük", "cosmetic": "Kozmetik"}


class InvalidTransition(Exception):
    pass


@dataclass
class Incident:
    id: str
    page: str
    title: str
    severity: str
    state: str = OPEN
    explanation: str = ""
    affected_area: str = ""
    provider: str = ""
    expected: str = "Sayfa onaylı baseline görüntüsüyle aynı görünmeli."
    actual: str = ""
    screenshots: dict = field(default_factory=dict)
    occurrences: int = 1
    history: list = field(default_factory=list)

    @property
    def priority(self):
        return PRIORITY.get(self.severity, "P3")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def transition(incident, new_state, note=""):
    if (incident.state, new_state) not in VALID_TRANSITIONS:
        raise InvalidTransition(f"{incident.id}: '{incident.state}' durumundan '{new_state}' durumuna geçilemez.")
    incident.history.append({"time": now(), "from": incident.state, "to": new_state, "note": note})
    incident.state = new_state


def find_latest(incidents, page):
    matches = [incident for incident in incidents if incident.page == page]
    return matches[-1] if matches else None


def update_details(incident, verdict, result):
    incident.title = verdict.suggested_title
    incident.severity = verdict.severity
    incident.explanation = verdict.explanation_tr
    incident.affected_area = verdict.affected_area
    incident.provider = verdict.provider
    incident.actual = (
        f"{verdict.explanation_tr} (SSIM {result.ssim:.4f}, değişen piksel %{result.diff_ratio * 100:.3f}, "
        f"{len(result.regions)} fark bölgesi)"
    )
    incident.screenshots = {
        "baseline": result.baseline_path,
        "current": result.current_path,
        "diff": result.diff_path,
    }


def record_failure(incidents, verdict, result):
    """FAIL için olay açar; aynı sayfada açık olay varsa kopya açmaz, onu günceller."""
    incident = find_latest(incidents, result.page)
    if incident and incident.state in ACTIVE_STATES:
        incident.occurrences += 1
    elif incident and incident.state == CLOSED:
        transition(incident, REOPENED, "Onay testinden sonra hata yeniden görüldü.")
        incident.occurrences += 1
    else:
        incident = Incident(id=f"INC-{len(incidents) + 1:03d}", page=result.page, title="", severity="")
        incident.history.append({"time": now(), "from": "", "to": OPEN, "note": "Görsel regresyon testinde FAIL."})
        incidents.append(incident)
    update_details(incident, verdict, result)
    return incident


def record_pass(incidents, page):
    """Sayfa PASS olduysa açık olayı onay testiyle kapatır."""
    incident = find_latest(incidents, page)
    if incident and incident.state in ACTIVE_STATES:
        transition(incident, CLOSED, "Onay testi geçti: sayfa baseline ile uyumlu.")
        return incident
    return None


def load_incidents(path):
    path = Path(path)
    if not path.exists():
        return []
    return [Incident(**item) for item in json.loads(path.read_text(encoding="utf-8"))]


def save_incidents(path, incidents):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(incident) for incident in incidents]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def to_markdown(incident, page_title):
    shots = "\n".join(f"- {name}: `{path}`" for name, path in incident.screenshots.items())
    history = "\n".join(
        f"| {item['time']} | {item['from'] or '–'} | {item['to']} | {item['note']} |" for item in incident.history
    )
    return f"""# {incident.id}: {incident.title}

| Alan | Değer |
| --- | --- |
| Durum | {incident.state} |
| Sayfa | {page_title} |
| Önem | {SEVERITY_TR.get(incident.severity, incident.severity)} |
| Öncelik | {incident.priority} |
| Etkilenen alan | {incident.affected_area} |
| Tekrar | 3/3 denemede görüldü |
| Görülme sayısı | {incident.occurrences} |
| Kararı veren | {incident.provider} |

## Yeniden üretme adımları

1. `docker compose up -d app selenium` ile uygulamayı ve tarayıcıyı başlat.
2. `python -m visionguard run` komutunu çalıştır.
3. {page_title} sayfasının görüntüsünü baseline ile karşılaştır.

## Beklenen sonuç

{incident.expected}

## Gerçekleşen sonuç

{incident.actual}

## Ekran görüntüleri

{shots}

## Durum geçmişi

| Zaman | Önceki | Sonraki | Not |
| --- | --- | --- | --- |
{history}
"""
