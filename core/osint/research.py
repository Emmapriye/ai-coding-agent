from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class ResearchQuery:
    query: str
    purpose: str
    priority: float
    created_at: str


class OSINTResearchEngine:

    def __init__(self):
        self.queries = []

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def generate(self, objective, keywords):
        self.queries = []

        objective = " ".join(
            objective.strip().split()
        )

        seen = set()

        for keyword in keywords:

            keyword = " ".join(
                keyword.strip().lower().split()
            )

            if not keyword:
                continue

            # Prevent duplicate queries.
            if keyword in seen:
                continue

            seen.add(keyword)

            # IMPORTANT:
            # The keyword itself is the research query.
            # The objective is retained as context,
            # not appended to the actual search query.
            query = keyword

            priority = self.clamp(
                0.5 + min(
                    len(keyword) / 30,
                    0.4,
                )
            )

            item = ResearchQuery(
                query=query,
                purpose=(
                    f"Research information related "
                    f"to {keyword}"
                ),
                priority=priority,
                created_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )

            self.queries.append(item)

        self.queries.sort(
            key=lambda x: x.priority,
            reverse=True,
        )

        return [
            asdict(item)
            for item in self.queries
        ]

    def rank(self, queries):
        return sorted(
            queries,
            key=lambda x: x.get(
                "priority",
                0.0,
            ),
            reverse=True,
        )

    def status(self):
        return {
            "queries": len(self.queries),
            "status": (
                "ready"
                if self.queries
                else "empty"
            ),
        }
