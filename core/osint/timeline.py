from collections import defaultdict
from datetime import datetime, timezone


class TimelineEngine:

    def __init__(self, observation_store):
        self.observation_store = observation_store

    @staticmethod
    def _parse_time(value):
        if not value:
            return None

        try:
            return datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )
        except (
            ValueError,
            TypeError,
        ):
            return None

    @staticmethod
    def _claim_key(claim):
        return " ".join(
            str(claim or "")
            .strip()
            .lower()
            .split()
        )

    def status(self):
        return {
            "status": "ready",
            "observations": self.observation_store.count(),
        }

    def build_claim_timeline(self, claim):
        target = self._claim_key(claim)

        observations = [
            observation
            for observation in self.observation_store.all()
            if self._claim_key(
                observation.get("claim")
            ) == target
        ]

        observations.sort(
            key=lambda item: (
                self._parse_time(
                    item.get("observed_at")
                )
                or datetime.min.replace(
                    tzinfo=timezone.utc
                )
            )
        )

        if not observations:
            return {
                "status": "unknown",
                "claim": claim,
                "observations": 0,
                "events": [],
            }

        events = []

        for index, observation in enumerate(
            observations,
            start=1,
        ):
            events.append({
                "sequence": index,
                "observation_id": (
                    observation.get(
                        "observation_id"
                    )
                ),
                "source_identity_key": (
                    observation.get(
                        "source_identity_key"
                    )
                ),
                "source_name": (
                    observation.get(
                        "source_name"
                    )
                ),
                "observed_at": (
                    observation.get(
                        "observed_at"
                    )
                ),
                "verification_status": (
                    observation.get(
                        "verification_status"
                    )
                ),
                "verification_confidence": (
                    observation.get(
                        "verification_confidence",
                        0.0,
                    )
                ),
                "source_reliability": (
                    observation.get(
                        "source_reliability",
                        0.0,
                    )
                ),
                "corroboration": (
                    observation.get(
                        "corroboration",
                        0.0,
                    )
                ),
                "conflict_status": (
                    observation.get(
                        "conflict_status"
                    )
                ),
                "fusion_confidence": (
                    observation.get(
                        "fusion_confidence",
                        0.0,
                    )
                ),
            })

        first = observations[0]
        latest = observations[-1]

        return {
            "status": "established",
            "claim": claim,
            "observations": len(
                observations
            ),
            "first_observed_at": (
                first.get("observed_at")
            ),
            "latest_observed_at": (
                latest.get("observed_at")
            ),
            "first_source": (
                first.get("source_identity_key")
            ),
            "latest_source": (
                latest.get("source_identity_key")
            ),
            "events": events,
        }

    def build_source_timeline(
        self,
        source_identity_key,
    ):
        observations = [
            observation
            for observation in self.observation_store.all()
            if observation.get(
                "source_identity_key"
            ) == source_identity_key
        ]

        observations.sort(
            key=lambda item: (
                self._parse_time(
                    item.get("observed_at")
                )
                or datetime.min.replace(
                    tzinfo=timezone.utc
                )
            )
        )

        return {
            "status": (
                "established"
                if observations
                else "unknown"
            ),
            "source_identity_key": (
                source_identity_key
            ),
            "observations": len(
                observations
            ),
            "events": observations,
        }

    def claims_timeline(self):
        grouped = defaultdict(list)

        for observation in (
            self.observation_store.all()
        ):
            grouped[
                self._claim_key(
                    observation.get("claim")
                )
            ].append(observation)

        output = []

        for observations in grouped.values():
            claim = observations[0].get(
                "claim",
                "",
            )

            timeline = (
                self.build_claim_timeline(
                    claim
                )
            )

            output.append(timeline)

        output.sort(
            key=lambda item: (
                item.get(
                    "latest_observed_at"
                )
                or ""
            ),
            reverse=True,
        )

        return output
