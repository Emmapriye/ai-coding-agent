import json
from pathlib import Path
from dataclasses import dataclass, asdict


STATE_FILE = Path("memory/learning_state.json")


@dataclass
class LearningEngine:
    perspective: float = 1.0
    ambition: float = 1.0
    precision: float = 1.0
    successful_decisions: int = 0
    failed_decisions: int = 0

    @classmethod
    def load(cls):
        if STATE_FILE.exists():
            try:
                data = json.loads(STATE_FILE.read_text())

                allowed = {
                    "perspective",
                    "ambition",
                    "precision",
                    "successful_decisions",
                    "failed_decisions",
                }

                data = {
                    key: value
                    for key, value in data.items()
                    if key in allowed
                }

                return cls(**data)

            except (json.JSONDecodeError, TypeError, ValueError):
                pass

        return cls()

    def save(self):
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

        STATE_FILE.write_text(
            json.dumps(asdict(self), indent=2)
        )

    def learn(
        self,
        decision: dict,
        outcome: str,
        success: bool,
    ):
        adjustment = 0.1 if success else -0.1

        category = decision.get("category", "")

        if category == "perspective":
            self.perspective += adjustment

        elif category == "ambition":
            self.ambition += adjustment

        elif category == "precision":
            self.precision += adjustment

        if success:
            self.successful_decisions += 1
        else:
            self.failed_decisions += 1

        # Keep intelligence weights within safe bounds.
        self.perspective = max(
            0.1, min(self.perspective, 10.0)
        )

        self.ambition = max(
            0.1, min(self.ambition, 10.0)
        )

        self.precision = max(
            0.1, min(self.precision, 10.0)
        )

        self.save()

        return {
            "success": success,
            "outcome": outcome,
            "new_weights": {
                "perspective": round(self.perspective, 3),
                "ambition": round(self.ambition, 3),
                "precision": round(self.precision, 3),
            },
            "successful_decisions": self.successful_decisions,
            "failed_decisions": self.failed_decisions,
        }
