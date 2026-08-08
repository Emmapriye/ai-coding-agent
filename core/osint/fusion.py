from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class FusionResult:
    claim: str
    source_count: int
    supporting_sources: int
    contradicting_sources: int
    corroboration_score: float
    verification_score: float
    conflict_score: float
    source_quality_score: float
    final_confidence: float
    disposition: str
    assessed_at: str


class IntelligenceFusionEngine:

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def fuse(
        self,
        claim,
        sources,
        corroboration,
        verification,
        conflict,
    ):
        source_count = len(sources)

        supporting = corroboration.get(
            "supporting_sources",
            0,
        )

        contradicting = corroboration.get(
            "contradicting_sources",
            0,
        )

        corroboration_score = self.clamp(
            corroboration.get(
                "corroboration",
                0.0,
            )
        )

        verification_score = self.clamp(
            verification.get(
                "confidence",
                0.0,
            )
        )

        conflict_ratio = self.clamp(
            conflict.get(
                "conflict_ratio",
                0.0,
            )
        )

        conflict_score = self.clamp(
            1.0 - conflict_ratio
        )

        source_confidences = []

        for source in sources:
            source_confidences.append(
                self.clamp(
                    source.get(
                        "confidence",
                        0.0,
                    )
                )
            )

        if source_confidences:
            source_quality = (
                sum(source_confidences)
                / len(source_confidences)
            )
        else:
            source_quality = 0.0

        source_quality = self.clamp(
            source_quality
        )

        final_confidence = self.clamp(
            source_quality * 0.25
            + corroboration_score * 0.30
            + verification_score * 0.30
            + conflict_score * 0.15
        )

        # -----------------------------------------
        # Decision policy
        # -----------------------------------------

        if source_count == 0:
            disposition = "insufficient_evidence"

        elif contradicting > 0:
            disposition = "review"

        elif final_confidence >= 0.80:
            disposition = "accept"

        elif final_confidence >= 0.60:
            disposition = "provisional"

        else:
            disposition = "low_confidence"

        return asdict(
            FusionResult(
                claim=claim,
                source_count=source_count,
                supporting_sources=supporting,
                contradicting_sources=contradicting,
                corroboration_score=corroboration_score,
                verification_score=verification_score,
                conflict_score=conflict_score,
                source_quality_score=source_quality,
                final_confidence=final_confidence,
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
