from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class SourceAssessment:
    source: str
    source_type: str
    reliability: float
    recency: float
    corroboration: float
    evidence_quality: float
    confidence: float
    assessed_at: str


class SourceIntelligence:

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def assess(
        self,
        source,
        source_type="unknown",
        reliability=0.5,
        recency=0.5,
        corroboration=0.0,
        evidence_quality=0.5,
    ):
        reliability = self.clamp(reliability)
        recency = self.clamp(recency)
        corroboration = self.clamp(corroboration)
        evidence_quality = self.clamp(evidence_quality)

        confidence = (
            reliability * 0.30
            + recency * 0.15
            + corroboration * 0.25
            + evidence_quality * 0.30
        )

        result = SourceAssessment(
            source=source,
            source_type=source_type,
            reliability=reliability,
            recency=recency,
            corroboration=corroboration,
            evidence_quality=evidence_quality,
            confidence=self.clamp(confidence),
            assessed_at=datetime.now(
                timezone.utc
            ).isoformat(),
        )

        return asdict(result)

    def compare(self, assessments):
        if not assessments:
            return {
                "count": 0,
                "average_confidence": 0.0,
                "highest_confidence": None,
            }

        ordered = sorted(
            assessments,
            key=lambda x: x.get("confidence", 0.0),
            reverse=True,
        )

        average = sum(
            item.get("confidence", 0.0)
            for item in assessments
        ) / len(assessments)

        return {
            "count": len(assessments),
            "average_confidence": round(average, 4),
            "highest_confidence": ordered[0],
        }

    def should_store(self, assessment, threshold=0.50):
        return (
            assessment.get("confidence", 0.0)
            >= threshold
        )

    def explain(self, assessment):
        confidence = assessment.get(
            "confidence",
            0.0,
        )

        if confidence >= 0.85:
            level = "high"
        elif confidence >= 0.65:
            level = "moderate"
        elif confidence >= 0.40:
            level = "low"
        else:
            level = "very_low"

        return {
            "confidence": confidence,
            "confidence_level": level,
            "factors": {
                "reliability": assessment.get(
                    "reliability",
                    0.0,
                ),
                "recency": assessment.get(
                    "recency",
                    0.0,
                ),
                "corroboration": assessment.get(
                    "corroboration",
                    0.0,
                ),
                "evidence_quality": assessment.get(
                    "evidence_quality",
                    0.0,
                ),
            },
        }
