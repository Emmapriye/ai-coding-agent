from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime, timezone
import json


STATE_FILE = Path("memory/osint/knowledge.json")


@dataclass
class KnowledgeItem:
    topic: str
    claim: str
    source: str
    source_type: str = "unknown"
    confidence: float = 0.0
    collected_at: str = ""
    verified: bool = False


class KnowledgeStore:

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

            items = [
                KnowledgeItem(**item)
                for item in data
                if isinstance(item, dict)
            ]

            return cls(items)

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
                [asdict(item) for item in self.items],
                indent=2,
            )
        )

    def add(
        self,
        topic,
        claim,
        source,
        source_type="unknown",
        confidence=0.0,
        verified=False,
    ):
        item = KnowledgeItem(
            topic=topic,
            claim=claim,
            source=source,
            source_type=source_type,
            confidence=max(
                0.0,
                min(1.0, float(confidence)),
            ),
            collected_at=datetime.now(
                timezone.utc
            ).isoformat(),
            verified=verified,
        )

        self.items.append(item)
        self.save()

        return asdict(item)

    def search(self, query):
        query = query.lower()

        results = []

        for item in self.items:
            text = (
                item.topic + " " +
                item.claim + " " +
                item.source
            ).lower()

            if query in text:
                results.append(
                    asdict(item)
                )

        return results

    def status(self):
        return {
            "total_items": len(self.items),
            "verified_items": sum(
                1 for item in self.items
                if item.verified
            ),
            "average_confidence": round(
                (
                    sum(
                        item.confidence
                        for item in self.items
                    )
                    / len(self.items)
                ),
                4,
            ) if self.items else 0.0,
        }
