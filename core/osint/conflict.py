from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class ConflictResult:
    claim: str
    supporting_sources: int
    contradicting_sources: int
    independent_sources: int
    agreement_ratio: float
    conflict_ratio: float
    conflict_level: str
    confidence: float
    disposition: str
    assessed_at: str


class ConflictAnalyzer:

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def analyze(self, claim, sources):

        if not sources:
            return asdict(
                ConflictResult(
                    claim=claim,
                    supporting_sources=0,
                    contradicting_sources=0,
                    independent_sources=0,
                    agreement_ratio=0.0,
                    conflict_ratio=0.0,
                    conflict_level="unknown",
                    confidence=0.0,
                    disposition="insufficient_evidence",
                    assessed_at=datetime.now(
                        timezone.utc
                    ).isoformat(),
                )
            )

        source_map = {}

        for source in sources:

            name = str(
                source.get(
                    "source",
                    "unknown",
                )
            ).strip()

            if not name:
                name = "unknown"

            confidence = self.clamp(
                source.get(
                    "confidence",
                    0.0,
                )
            )

            supports = bool(
                source.get(
                    "supports",
                    True,
                )
            )

            existing = source_map.get(name)

            if (
                existing is None
                or confidence > existing["confidence"]
            ):
                source_map[name] = {
                    "confidence": confidence,
                    "supports": supports,
                }

        independent = len(source_map)

        supporting = sum(
            1
            for item in source_map.values()
            if item["supports"]
        )

        contradicting = sum(
            1
            for item in source_map.values()
            if not item["supports"]
        )

        total = supporting + contradicting

        agreement_ratio = (
            supporting / total
            if total
            else 0.0
        )

        conflict_ratio = (
            contradicting / total
            if total
            else 0.0
        )

        confidence_values = [
            item["confidence"]
            for item in source_map.values()
        ]

        average_confidence = (
            sum(confidence_values)
            / len(confidence_values)
            if confidence_values
            else 0.0
        )

        # Contradicting evidence reduces confidence.
        confidence = self.clamp(
            average_confidence
            * agreement_ratio
        )

        if contradicting == 0:
            conflict_level = "none"

        elif conflict_ratio < 0.34:
            conflict_level = "low"

        elif conflict_ratio < 0.50:
            conflict_level = "moderate"

        else:
            conflict_level = "high"

        # Conservative disposition.
        if independent == 0:
            disposition = "insufficient_evidence"

        elif (
            contradicting == 0
            and confidence >= 0.80
        ):
            disposition = "accept"

        elif conflict_level in {
            "moderate",
            "high",
        }:
            disposition = "review"

        elif confidence >= 0.65:
            disposition = "accept"

        else:
            disposition = "review"

        return asdict(
            ConflictResult(
                claim=claim,
                supporting_sources=supporting,
                contradicting_sources=contradicting,
                independent_sources=independent,
                agreement_ratio=self.clamp(
                    agreement_ratio
                ),
                conflict_ratio=self.clamp(
                    conflict_ratio
                ),
                conflict_level=conflict_level,
                confidence=confidence,
                disposition=disposition,
                assessed_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )
        )

    def status(self):
        return {
            "status": "ready"
        }
