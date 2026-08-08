from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass
class VerificationResult:
    claim: str
    supporting_sources: int
    contradicting_sources: int
    total_sources: int
    corroboration: float
    confidence: float
    status: str
    verified_at: str


class OSINTVerifier:

    def __init__(self):
        pass

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def verify(
        self,
        claim,
        supporting_sources,
        contradicting_sources,
        source_confidences=None,
    ):
        source_confidences = source_confidences or []

        supporting_sources = max(
            0,
            int(supporting_sources),
        )

        contradicting_sources = max(
            0,
            int(contradicting_sources),
        )

        total_sources = (
            supporting_sources
            + contradicting_sources
        )

        if total_sources == 0:
            return asdict(
                VerificationResult(
                    claim=claim,
                    supporting_sources=0,
                    contradicting_sources=0,
                    total_sources=0,
                    corroboration=0.0,
                    confidence=0.0,
                    status="insufficient_evidence",
                    verified_at=datetime.now(
                        timezone.utc
                    ).isoformat(),
                )
            )

        corroboration = (
            supporting_sources / total_sources
        )

        if source_confidences:
            average_source_confidence = (
                sum(
                    self.clamp(value)
                    for value in source_confidences
                )
                / len(source_confidences)
            )
        else:
            average_source_confidence = 0.5

        confidence = (
            corroboration * 0.60
            + average_source_confidence * 0.40
        )

        confidence = self.clamp(confidence)

        if (
            supporting_sources > 0
            and contradicting_sources == 0
            and confidence >= 0.80
        ):
            status = "strongly_supported"

        elif (
            supporting_sources > contradicting_sources
            and confidence >= 0.60
        ):
            status = "supported"

        elif (
            contradicting_sources > supporting_sources
        ):
            status = "contradicted"

        else:
            status = "uncertain"

        return asdict(
            VerificationResult(
                claim=claim,
                supporting_sources=supporting_sources,
                contradicting_sources=contradicting_sources,
                total_sources=total_sources,
                corroboration=self.clamp(
                    corroboration
                ),
                confidence=confidence,
                status=status,
                verified_at=datetime.now(
                    timezone.utc
                ).isoformat(),
            )
        )


if __name__ == "__main__":

    verifier = OSINTVerifier()

    result = verifier.verify(
        claim="Example public claim",
        supporting_sources=3,
        contradicting_sources=0,
        source_confidences=[
            0.80,
            0.90,
            0.85,
        ],
    )

    print(result)
