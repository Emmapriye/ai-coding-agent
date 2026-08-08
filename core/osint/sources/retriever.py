from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class RetrievedSource:
    title: str
    content: str
    source: str
    url: str
    source_type: str
    retrieved_at: str
    metadata: dict


class PublicSourceRetriever:

    def __init__(self):
        self.results = []

    def add_result(
        self,
        title,
        content,
        source,
        url,
        source_type="public_web",
        metadata=None,
    ):
        """
        Register information retrieved from a
        permitted public source.

        This component only retrieves/registers
        information. Verification happens later.
        """

        result = RetrievedSource(
            title=title,
            content=content,
            source=source,
            url=url,
            source_type=source_type,
            retrieved_at=datetime.now(
                timezone.utc
            ).isoformat(),
            metadata=metadata or {},
        )

        self.results.append(result)

        return asdict(result)

    def all(self):
        return [
            asdict(result)
            for result in self.results
        ]

    def search_local(self, query):
        """
        Search already-retrieved records.

        This does not perform an internet search.
        """

        query = query.lower()

        matches = []

        for result in self.results:

            searchable = (
                result.title
                + " "
                + result.content
                + " "
                + result.source
            ).lower()

            if query in searchable:
                matches.append(
                    asdict(result)
                )

        return matches

    def count(self):
        return len(self.results)

    def clear(self):
        self.results.clear()

    def status(self):
        return {
            "results": len(self.results),
            "status": (
                "ready"
                if self.results
                else "empty"
            ),
        }
