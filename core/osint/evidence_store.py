from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json


STATE_FILE = Path("memory/osint/evidence.json")


@dataclass
class EvidenceItem:
    evidence_id: str
    claim: str
    source: str
    url: str
    source_type: str
    confidence: float
    verified: bool
    status: str
    collected_at: str


class EvidenceStore:

    def __init__(self, items=None):
        self.items = items or []

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            return cls([
                EvidenceItem(**item)
                for item in data
                if isinstance(item, dict)
            ])

        except (
            json.JSONDecodeError,
            TypeError,
            ValueError,
        ):
            return cls()

    def save(self):
        STATE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        STATE_FILE.write_text(
            json.dumps(
                [
                    asdict(item)
                    for item in self.items
                ],
                indent=2,
            )
        )

    @staticmethod
    def make_id(claim, source, url):
        raw = (
            claim.strip().lower()
            + "|"
            + source.strip().lower()
            + "|"
            + url.strip().lower()
        )

        return hashlib.sha256(
            raw.encode("utf-8")
        ).hexdigest()[:16]

    def add(self, evidence):
        evidence_id = self.make_id(
            evidence["claim"],
            evidence["source"],
            evidence["url"],
        )

        for item in self.items:
            if item.evidence_id == evidence_id:
                return {
                    "stored": False,
                    "duplicate": True,
                    "evidence_id": evidence_id,
                    "item": asdict(item),
                }

        item = EvidenceItem(
            evidence_id=evidence_id,
            claim=evidence["claim"],
            source=evidence["source"],
            url=evidence["url"],
            source_type=evidence["source_type"],
            confidence=float(
                evidence["final_confidence"]
            ),
            verified=bool(
                evidence["verified"]
            ),
            status=evidence["status"],
            collected_at=datetime.now(
                timezone.utc
            ).isoformat(),
        )

        self.items.append(item)
        self.save()

        return {
            "stored": True,
            "duplicate": False,
            "evidence_id": evidence_id,
            "item": asdict(item),
        }

    def search(self, query):
        query = query.lower()

        return [
            asdict(item)
            for item in self.items
            if query in (
                item.claim + " "
                + item.source
            ).lower()
        ]

    def status(self):
        return {
            "total_evidence": len(self.items),
            "verified_evidence": sum(
                1
                for item in self.items
                if item.verified
            ),
            "high_confidence": sum(
                1
                for item in self.items
                if item.status == "high_confidence"
            ),
            "status": (
                "ready"
                if self.items
                else "empty"
            ),
        }
