from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


@dataclass
class Alert:
    alert_id: str
    event_type: str
    severity: str
    claim: str
    source_count: int
    sources: list
    confidence: float
    message: str
    created_at: str

    def to_dict(self):
        return asdict(self)


class AlertEngine:

    SEVERITY_RANK = {
        "low": 1,
        "medium": 2,
        "high": 3,
        "critical": 4,
    }

    def __init__(
        self,
        path="memory/alerts.json",
    ):
        self.path = Path(path)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.alerts = self._load()

    def _load(self):

        if not self.path.exists():
            return []

        try:
            with self.path.open(
                "r",
                encoding="utf-8",
            ) as f:

                data = json.load(f)

                if isinstance(data, list):
                    return data

        except (
            json.JSONDecodeError,
            OSError,
        ):
            pass

        return []

    def save(self):

        temp = self.path.with_suffix(".tmp")

        with temp.open(
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                self.alerts,
                f,
                indent=2,
                sort_keys=True,
            )

        temp.replace(self.path)

    def _event_key(self, event):

        raw = "|".join(
            [
                str(event.get("event_type", "")),
                str(event.get("claim", "")),
                str(event.get("latest_source", "")),
            ]
        )

        return hashlib.sha256(
            raw.strip().lower().encode("utf-8")
        ).hexdigest()

    def _message(self, event):

        event_type = event.get(
            "event_type",
            "UNKNOWN",
        )

        claim = event.get(
            "claim",
            "",
        )

        source_count = event.get(
            "source_count",
            0,
        )

        if event_type == "NEW_SOURCE":

            return (
                f"Claim gained an independent source "
                f"({source_count} sources): {claim}"
            )

        if event_type == "ESTABLISHED_CLAIM":

            return (
                f"Claim established: {claim}"
            )

        return (
            f"OSINT event {event_type}: {claim}"
        )

    def create_alert(self, event):

        if not event:
            return None

        event_key = self._event_key(event)

        for existing in self.alerts:

            if existing.get(
                "event_key"
            ) == event_key:

                return {
                    "created": False,
                    "duplicate": True,
                    "alert": existing,
                }

        alert = Alert(
            alert_id=event_key,
            event_type=event.get(
                "event_type",
                "UNKNOWN",
            ),
            severity=event.get(
                "severity",
                "low",
            ),
            claim=event.get(
                "claim",
                "",
            ),
            source_count=event.get(
                "source_count",
                0,
            ),
            sources=event.get(
                "sources",
                [],
            ),
            confidence=event.get(
                "latest_confidence",
                0.0,
            ),
            message=self._message(event),
            created_at=datetime.now(
                timezone.utc
            ).isoformat(),
        )

        output = alert.to_dict()

        output["event_key"] = event_key

        self.alerts.append(output)

        self.save()

        return {
            "created": True,
            "duplicate": False,
            "alert": output,
        }

    def process(self, event):

        return self.create_alert(event)

    def all(self):

        return list(self.alerts)

    def count(self):

        return len(self.alerts)

    def status(self):

        return {
            "status": "ready",
            "alerts": len(self.alerts),
            "path": str(self.path),
        }
