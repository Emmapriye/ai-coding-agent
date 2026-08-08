from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from core.osint.source_reputation_store import SourceReputationStore


@dataclass
class SourceReliabilityResult:
    source: str
    source_type: str
    reliability: float
    recency: float
    evidence_quality: float
    corroboration: float
    confidence: float
    tier: str
    assessed_at: str


class SourceReliabilityEngine:

    def __init__(
        self,
        reputation_store=None,
    ):
        self.assessments = []

        self.reputation_store = (
            reputation_store
            or SourceReputationStore()
        )

        self.reputation = (
            self.reputation_store.data
        )

    @staticmethod
    def clamp(value):
        return round(
            max(0.0, min(1.0, float(value))),
            4,
        )

    def _source_type_score(self, source_type):
        scores = {
            "official": 0.80,
            "government": 0.85,
            "academic": 0.85,
            "research": 0.80,
            "public_web": 0.50,
            "news": 0.65,
            "social_media": 0.35,
            "unknown": 0.30,
        }

        return scores.get(
            str(source_type).lower().strip(),
            0.30,
        )

    def _historical_reliability(self, source):
        history = self.reputation.get(source)

        if not history:
            return None

        verified = history["verified"]
        total = history["total"]

        if total == 0:
            return None

        # Bayesian-style smoothing keeps a small history
        # from producing extreme reliability values.
        prior_verified = 2.0
        prior_unverified = 1.0

        reliability = (
            prior_verified
            + verified
        ) / (
            prior_verified
            + prior_unverified
            + total
        )

        return self.clamp(
            reliability
        )

    def assess(
        self,
        source,
        source_type="unknown",
        reliability=None,
        recency=0.5,
        evidence_quality=0.5,
        corroboration=0.0,
    ):
        source = str(
            source or "unknown"
        ).strip()

        if not source:
            source = "unknown"

        source_type = str(
            source_type or "unknown"
        ).strip().lower()

        historical = self._historical_reliability(
            source
        )

        if reliability is None:

            if historical is not None:
                reliability = historical

            else:
                reliability = self._source_type_score(
                    source_type
                )

        reliability = self.clamp(
            reliability
        )

        recency = self.clamp(
            recency
        )

        evidence_quality = self.clamp(
            evidence_quality
        )

        corroboration = self.clamp(
            corroboration
        )

        confidence = self.clamp(
            reliability * 0.40
            + recency * 0.15
            + evidence_quality * 0.25
            + corroboration * 0.20
        )

        if confidence >= 0.85:
            tier = "A"

        elif confidence >= 0.70:
            tier = "B"

        elif confidence >= 0.50:
            tier = "C"

        elif confidence >= 0.30:
            tier = "D"

        else:
            tier = "E"

        result = SourceReliabilityResult(
            source=source,
            source_type=source_type,
            reliability=reliability,
            recency=recency,
            evidence_quality=evidence_quality,
            corroboration=corroboration,
            confidence=confidence,
            tier=tier,
            assessed_at=datetime.now(
                timezone.utc
            ).isoformat(),
        )

        output = asdict(result)

        self.assessments.append(
            output
        )

        return output

    def record_outcome(
        self,
        source,
        verified,
    ):
        source = str(
            source or "unknown"
        ).strip()

        result = self.reputation_store.record_outcome(
            source,
            verified,
        )

        # Keep the in-memory reference synchronized
        # with the persistent store.
        self.reputation = (
            self.reputation_store.data
        )

        return result

    def get_reputation(self, source):
        source = str(
            source or "unknown"
        ).strip()

        history = self.reputation.get(
            source
        )

        if not history:
            return {
                "source": source,
                "verified": 0,
                "unverified": 0,
                "total": 0,
                "historical_reliability": 0.0,
            }

        # Bayesian-style smoothing prevents a source
        # from becoming "perfect" after only one success.
        prior_verified = 2.0
        prior_unverified = 1.0

        reliability = self.clamp(
            (
                prior_verified
                + history["verified"]
            )
            /
            (
                prior_verified
                + prior_unverified
                + history["total"]
            )
        )

        return {
            "source": source,
            **history,
            "historical_reliability": reliability,
        }

    def status(self):
        return {
            "status": "ready",
            "assessments": len(
                self.assessments
            ),
            "tracked_sources": len(
                self.reputation
            ),
        }
