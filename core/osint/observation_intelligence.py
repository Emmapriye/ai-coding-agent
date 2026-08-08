from collections import defaultdict
from datetime import datetime, timezone


class ObservationIntelligence:

    def __init__(self, observation_store):
        self.observation_store = observation_store

    @staticmethod
    def _normalize_claim(claim):
        return " ".join(
            str(claim or "").strip().lower().split()
        )

    def analyze_claim(self, claim):
        """
        Analyze the historical observations associated
        with one normalized claim.
        """

        normalized = self._normalize_claim(claim)

        observations = [
            observation
            for observation in self.observation_store.all()
            if self._normalize_claim(
                observation.get("claim")
            ) == normalized
        ]

        if not observations:
            return {
                "status": "new",
                "claim": claim,
                "observations": 0,
                "sources": [],
                "source_count": 0,
                "average_confidence": 0.0,
                "average_reliability": 0.0,
                "conflicts": 0,
            }

        sources = sorted(
            {
                observation.get(
                    "source_identity_key",
                    "unknown",
                )
                for observation in observations
            }
        )

        confidence_values = [
            float(
                observation.get(
                    "fusion_confidence",
                    0.0,
                )
            )
            for observation in observations
        ]

        reliability_values = [
            float(
                observation.get(
                    "source_reliability",
                    0.0,
                )
            )
            for observation in observations
        ]

        conflicts = sum(
            1
            for observation in observations
            if observation.get(
                "conflict_status"
            ) not in (
                None,
                "",
                "none",
                "unknown",
            )
        )

        return {
            "status": (
                "conflicted"
                if conflicts
                else "established"
            ),
            "claim": claim,
            "observations": len(observations),
            "sources": sources,
            "source_count": len(sources),
            "average_confidence": round(
                sum(confidence_values)
                / len(confidence_values),
                4,
            ),
            "average_reliability": round(
                sum(reliability_values)
                / len(reliability_values),
                4,
            ),
            "conflicts": conflicts,
            "latest_observation": max(
                observations,
                key=lambda x: x.get(
                    "observed_at",
                    "",
                ),
            ),
        }

    def analyze_observation(self, observation):
        """
        Analyze one newly collected observation
        against historical observations.
        """

        claim = observation.get(
            "claim",
            "",
        )

        analysis = self.analyze_claim(claim)

        identity = observation.get(
            "source_identity_key",
            "unknown",
        )

        same_source = [
            item
            for item in self.observation_store.all()
            if self._normalize_claim(
                item.get("claim")
            ) == self._normalize_claim(claim)
            and item.get(
                "source_identity_key"
            ) == identity
        ]

        analysis.update(
            {
                "source_identity_key": identity,
                "same_source_observations": len(
                    same_source
                ),
                "analyzed_at": datetime.now(
                    timezone.utc
                ).isoformat(),
            }
        )

        return analysis

    def status(self):
        return {
            "status": "ready",
            "observations": (
                self.observation_store.count()
            ),
        }
