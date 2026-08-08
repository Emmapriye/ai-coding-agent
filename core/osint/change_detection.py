from datetime import datetime, timezone
from collections import defaultdict


class ChangeDetectionEngine:

    def __init__(self, observation_store):
        self.observation_store = observation_store

    @staticmethod
    def _normalize_claim(claim):
        return " ".join(
            str(claim or "").strip().lower().split()
        )

    @staticmethod
    def _clamp(value):
        return max(
            0.0,
            min(1.0, float(value)),
        )

    def _claim_observations(self, claim):
        claim_key = self._normalize_claim(claim)

        return [
            observation
            for observation in self.observation_store.all()
            if self._normalize_claim(
                observation.get("claim")
            ) == claim_key
        ]

    def detect_claim_change(self, claim):
        observations = self._claim_observations(claim)

        if not observations:
            return {
                "status": "new_claim",
                "event_type": "NEW_CLAIM",
                "claim": claim,
                "observations": 0,
                "detected_at": self._now(),
            }

        sources = {
            observation.get(
                "source_identity_key"
            )
            for observation in observations
        }

        latest = max(
            observations,
            key=lambda item: item.get(
                "collected_at",
                "",
            ),
        )

        previous = None

        ordered = sorted(
            observations,
            key=lambda item: item.get(
                "collected_at",
                "",
            ),
        )

        if len(ordered) >= 2:
            previous = ordered[-2]

        if previous is None:
            event_type = "ESTABLISHED_CLAIM"
            confidence_change = 0.0
        else:
            previous_confidence = float(
                previous.get(
                    "fusion_confidence",
                    0.0,
                )
            )

            latest_confidence = float(
                latest.get(
                    "fusion_confidence",
                    0.0,
                )
            )

            confidence_change = round(
                latest_confidence
                - previous_confidence,
                4,
            )

            previous_sources = {
                item.get(
                    "source_identity_key"
                )
                for item in ordered[:-1]
            }

            latest_source = latest.get(
                "source_identity_key"
            )

            if (
                latest_source
                not in previous_sources
            ):
                event_type = "NEW_SOURCE"

            elif (
                latest.get(
                    "conflict_status"
                )
                not in (
                    None,
                    "",
                    "none",
                    "unknown",
                )
            ):
                event_type = "CONFLICT_DETECTED"

            elif confidence_change >= 0.10:
                event_type = (
                    "CONFIDENCE_INCREASE"
                )

            elif confidence_change <= -0.10:
                event_type = (
                    "CONFIDENCE_DECREASE"
                )

            else:
                event_type = "CLAIM_UPDATE"

        severity = self._severity(
            event_type,
            confidence_change,
        )

        return {
            "status": "detected",
            "event_type": event_type,
            "claim": claim,
            "observations": len(observations),
            "source_count": len(sources),
            "sources": sorted(
                source
                for source in sources
                if source
            ),
            "latest_source": latest.get(
                "source_identity_key"
            ),
            "confidence_change": confidence_change,
            "latest_confidence": float(
                latest.get(
                    "fusion_confidence",
                    0.0,
                )
            ),
            "severity": severity,
            "detected_at": self._now(),
        }

    def detect_observation_change(
        self,
        observation,
    ):
        return self.detect_claim_change(
            observation.get("claim", "")
        )

    def detect_all(self):
        claims = {}

        for observation in (
            self.observation_store.all()
        ):
            claim = observation.get(
                "claim",
                "",
            )

            key = self._normalize_claim(
                claim
            )

            if key:
                claims[key] = claim

        return [
            self.detect_claim_change(claim)
            for claim in claims.values()
        ]

    def _severity(
        self,
        event_type,
        confidence_change,
    ):
        if event_type == "CONFLICT_DETECTED":
            return "high"

        if event_type == "NEW_SOURCE":
            return "medium"

        if abs(confidence_change) >= 0.25:
            return "high"

        if abs(confidence_change) >= 0.10:
            return "medium"

        return "low"

    @staticmethod
    def _now():
        return datetime.now(
            timezone.utc
        ).isoformat()

    def status(self):
        return {
            "status": "ready",
            "observations": (
                self.observation_store.count()
            ),
        }
