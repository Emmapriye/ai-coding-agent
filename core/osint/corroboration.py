from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class CorroborationResult:
    claim: str
    source_count: int
    independent_sources: int
    supporting_sources: int
    contradicting_sources: int
    corroboration: float
    average_source_confidence: float
    confidence: float
    status: str
    assessed_at: str


class CorroborationEngine:

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def assess(
        self,
        claim,
        sources,
    ):
        if not sources:
            return asdict(
                CorroborationResult(
                    claim=claim,
                    source_count=0,
                    independent_sources=0,
                    supporting_sources=0,
                    contradicting_sources=0,
                    corroboration=0.0,
                    average_source_confidence=0.0,
                    confidence=0.0,
                    status="insufficient_evidence",
                    assessed_at=datetime.now(
                        timezone.utc
                    ).isoformat(),
                )
            )

        # ---------------------------------------------
        # Keep only one assessment per source name.
        # ---------------------------------------------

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

            # If the same source appears multiple times,
            # retain the strongest confidence assessment.
            existing = source_map.get(name)

            if (
                existing is None
                or confidence > existing["confidence"]
            ):
                source_map[name] = {
                    "confidence": confidence,
                    "supports": supports,
                }

        independent_count = len(
            source_map
        )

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

        confidence_values = [
            item["confidence"]
            for item in source_map.values()
        ]

        average_source_confidence = (
            sum(confidence_values)
            / len(confidence_values)
            if confidence_values
            else 0.0
        )

        # ---------------------------------------------
        # Agreement score
        #
        # Supporting sources increase corroboration.
        # Contradicting sources reduce it.
        # ---------------------------------------------

        if independent_count > 0:

            corroboration = (
                supporting
                - contradicting
            ) / independent_count

            corroboration = self.clamp(
                corroboration
            )

        else:
            corroboration = 0.0

        # ---------------------------------------------
        # Independent-source bonus
        #
        # Multiple independent sources provide more
        # confidence than one source alone.
        # ---------------------------------------------

        if independent_count >= 4:
            independence_bonus = 1.0

        elif independent_count == 3:
            independence_bonus = 0.90

        elif independent_count == 2:
            independence_bonus = 0.75

        elif independent_count == 1:
            independence_bonus = 0.40

        else:
            independence_bonus = 0.0

        # ---------------------------------------------
        # Confidence fusion
        # ---------------------------------------------

        confidence = self.clamp(
            average_source_confidence * 0.45
            + corroboration * 0.35
            + independence_bonus * 0.20
        )

        # ---------------------------------------------
        # Status classification
        # ---------------------------------------------

        if contradicting > supporting:

            status = "contradicted"

        elif (
            independent_count >= 3
            and supporting >= 3
            and confidence >= 0.75
        ):

            status = "strongly_corroborated"

        elif (
            independent_count >= 2
            and supporting >= 2
            and confidence >= 0.65
        ):

            status = "corroborated"

        elif supporting >= 1:

            status = "weakly_supported"

        else:

            status = "insufficient_evidence"

        return asdict(
            CorroborationResult(
                claim=claim,
                source_count=len(sources),
                independent_sources=(
                    independent_count
                ),
                supporting_sources=supporting,
                contradicting_sources=(
                    contradicting
                ),
                corroboration=self.clamp(
                    corroboration
                ),
                average_source_confidence=(
                    self.clamp(
                        average_source_confidence
                    )
                ),
                confidence=confidence,
                status=status,
                assessed_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )
        )

    def status(self):
        return {
            "status": "ready"
        }
