from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class OSINTRecord:
    topic: str
    title: str
    content: str
    source: str
    source_type: str
    collected_at: str
    metadata: dict


class OSINTCollector:

    def __init__(self):
        self.records = []

    def collect(
        self,
        topic,
        title,
        content,
        source,
        source_type="public_web",
        metadata=None,
    ):
        """
        Register information obtained from a
        lawful public source.

        This layer does not decide whether the
        information is true.
        """

        record = OSINTRecord(
            topic=topic,
            title=title,
            content=content,
            source=source,
            source_type=source_type,
            collected_at=datetime.now(
                timezone.utc
            ).isoformat(),
            metadata=metadata or {},
        )

        self.records.append(record)

        return asdict(record)

    def all(self):
        return [
            asdict(record)
            for record in self.records
        ]

    def search(self, query):
        query = query.lower()

        results = []

        for record in self.records:
            searchable = (
                record.topic
                + " "
                + record.title
                + " "
                + record.content
                + " "
                + record.source
            ).lower()

            if query in searchable:
                results.append(
                    asdict(record)
                )

        return results

    def count(self):
        return len(self.records)

    def clear(self):
        self.records.clear()

    def status(self):
        return {
            "records": len(self.records),
            "status": (
                "ready"
                if self.records
                else "empty"
            ),
        }
