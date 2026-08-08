from datetime import datetime, timezone


class AlertTriageEngine:

    SEVERITY_WEIGHT = {
        "low": 1,
        "medium": 2,
        "high": 4,
        "critical": 6,
    }

    EVENT_WEIGHT = {
        "NEW_CLAIM": 2,
        "ESTABLISHED_CLAIM": 1,
        "NEW_SOURCE": 3,
        "CLAIM_UPDATE": 2,
        "CONFIDENCE_INCREASE": 2,
        "CONFIDENCE_DECREASE": 3,
        "CONFLICT_DETECTED": 6,
    }

    def __init__(
        self,
        alert_engine=None,
        minimum_alert_score=5,
    ):
        self.alert_engine = alert_engine
        self.minimum_alert_score = minimum_alert_score

    @staticmethod
    def _clamp(value):
        return max(
            0.0,
            min(1.0, float(value)),
        )

    def score(self, event):
        if not event:
            return {
                "score": 0,
                "priority": "ignore",
                "reasons": ["empty event"],
            }

        event_type = event.get(
            "event_type",
            "UNKNOWN",
        )

        severity = event.get(
            "severity",
            "low",
        )

        confidence = self._clamp(
            event.get(
                "latest_confidence",
                0.0,
            )
        )

        source_count = int(
            event.get(
                "source_count",
                0,
            )
        )

        confidence_change = abs(
            float(
                event.get(
                    "confidence_change",
                    0.0,
                )
            )
        )

        score = 0
        reasons = []

        severity_score = self.SEVERITY_WEIGHT.get(
            severity,
            1,
        )

        event_score = self.EVENT_WEIGHT.get(
            event_type,
            1,
        )

        score += severity_score
        score += event_score

        reasons.append(
            f"severity={severity}"
        )

        reasons.append(
            f"event_type={event_type}"
        )

        if confidence >= 0.90:
            score += 2
            reasons.append(
                "high confidence"
            )

        elif confidence >= 0.80:
            score += 1
            reasons.append(
                "strong confidence"
            )

        if source_count >= 3:
            score += 3
            reasons.append(
                "multiple independent sources"
            )

        elif source_count >= 2:
            score += 2
            reasons.append(
                "independent corroboration"
            )

        if confidence_change >= 0.25:
            score += 3
            reasons.append(
                "large confidence change"
            )

        elif confidence_change >= 0.10:
            score += 2
            reasons.append(
                "meaningful confidence change"
            )

        if event_type == "CONFLICT_DETECTED":
            score += 4
            reasons.append(
                "source conflict detected"
            )

        if score >= 10:
            priority = "critical"

        elif score >= 7:
            priority = "high"

        elif score >= self.minimum_alert_score:
            priority = "review"

        else:
            priority = "ignore"

        return {
            "score": score,
            "priority": priority,
            "reasons": reasons,
        }

    def triage(self, event):
        result = self.score(event)

        return {
            "status": "triaged",
            "event_type": event.get(
                "event_type",
                "UNKNOWN",
            ),
            "claim": event.get(
                "claim",
                "",
            ),
            "severity": event.get(
                "severity",
                "low",
            ),
            "confidence": float(
                event.get(
                    "latest_confidence",
                    0.0,
                )
            ),
            "source_count": int(
                event.get(
                    "source_count",
                    0,
                )
            ),
            "score": result["score"],
            "priority": result["priority"],
            "reasons": result["reasons"],
            "triaged_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

    def status(self):
        return {
            "status": "ready",
            "minimum_alert_score": (
                self.minimum_alert_score
            ),
        }
