import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path


FEEDBACK_FILE = Path("memory/feedback.json")


@dataclass
class Feedback:
    decision: str
    expected: str
    actual: str
    success: bool
    score: float
    timestamp: str


class FeedbackEngine:

    def __init__(self, path=FEEDBACK_FILE):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

        if not self.path.exists():
            self.path.write_text("[]")

    def _read(self):
        try:
            return json.loads(self.path.read_text())
        except (json.JSONDecodeError, OSError):
            return []

    def _write(self, data):
        self.path.write_text(
            json.dumps(data, indent=2)
        )

    def evaluate(
        self,
        decision: str,
        expected: str,
        actual: str,
        success: bool,
    ):
        score = 1.0 if success else -1.0

        feedback = Feedback(
            decision=decision,
            expected=expected,
            actual=actual,
            success=success,
            score=score,
            timestamp=datetime.now(
                timezone.utc
            ).isoformat(),
        )

        records = self._read()
        records.append(asdict(feedback))
        self._write(records)

        return asdict(feedback)

    def history(self):
        return self._read()

    def statistics(self):
        records = self._read()

        if not records:
            return {
                "total": 0,
                "successful": 0,
                "failed": 0,
                "success_rate": 0.0,
            }

        successful = sum(
            1 for item in records
            if item.get("success") is True
        )

        failed = len(records) - successful

        return {
            "total": len(records),
            "successful": successful,
            "failed": failed,
            "success_rate": round(
                successful / len(records),
                3,
            ),
        }
