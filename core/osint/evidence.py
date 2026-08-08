from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class EvidenceAssessment:
    claim: str
    source: str
    url: str
    source_type: str
    source_confidence: float
    verification_confidence: float
    final_confidence: float
    verified: bool
    status: str
    assessed_at: str


class EvidenceProcessor:

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def assess(
        self,
        claim,
        source,
        url="",
        source_type="unknown",
        source_confidence=0.5,
        verification_confidence=0.0,
        verified=False,
    ):

        source_confidence = self.clamp(
            source_confidence
        )

        verification_confidence = self.clamp(
            verification_confidence
        )

        final_confidence = self.clamp(
            (
                source_confidence * 0.45
                + verification_confidence * 0.55
            )
        )

        if verified and final_confidence >= 0.85:
            status = "high_confidence"

        elif final_confidence >= 0.65:
            status = "moderate_confidence"

        elif final_confidence >= 0.40:
            status = "low_confidence"

        else:
            status = "insufficient_confidence"

        return asdict(
            EvidenceAssessment(
                claim=claim,
                source=source,
                url=url,
                source_type=source_type,
                source_confidence=source_confidence,
                verification_confidence=verification_confidence,
                final_confidence=final_confidence,
                verified=verified,
                status=status,
                assessed_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )
        )

    def should_store(
        self,
        assessment,
        threshold=0.65,
    ):
        return (
            assessment["final_confidence"]
            >= threshold
            and assessment["status"]
            != "insufficient_confidence"
        )

    def status(self):
        return {
            "status": "ready"
        }
