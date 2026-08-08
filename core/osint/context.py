from dataclasses import dataclass, asdict


@dataclass
class OSINTContext:
    query: str
    evidence: list
    evidence_count: int
    average_confidence: float
    high_confidence_count: int


class OSINTContextEngine:

    def __init__(self, knowledge_store):
        self.knowledge = knowledge_store

    @staticmethod
    def clamp(value):
        return max(0.0, min(1.0, float(value)))

    def build(self, query, limit=10):
        results = self.knowledge.search(query)

        # Highest-confidence evidence first.
        results = sorted(
            results,
            key=lambda item: item.get(
                "confidence",
                0.0,
            ),
            reverse=True,
        )

        results = results[:limit]

        if not results:
            return asdict(
                OSINTContext(
                    query=query,
                    evidence=[],
                    evidence_count=0,
                    average_confidence=0.0,
                    high_confidence_count=0,
                )
            )

        confidences = [
            self.clamp(
                item.get("confidence", 0.0)
            )
            for item in results
        ]

        average_confidence = (
            sum(confidences)
            / len(confidences)
        )

        high_confidence_count = sum(
            1
            for value in confidences
            if value >= 0.80
        )

        return asdict(
            OSINTContext(
                query=query,
                evidence=results,
                evidence_count=len(results),
                average_confidence=round(
                    average_confidence,
                    4,
                ),
                high_confidence_count=(
                    high_confidence_count
                ),
            )
        )

    def status(self):
        return {
            "knowledge_items": len(
                self.knowledge.items
            ),
            "status": "ready",
        }
