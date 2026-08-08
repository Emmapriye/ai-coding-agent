from dataclasses import dataclass, asdict
from pathlib import Path
import json


STATE_FILE = Path("memory/tactical_state.json")


@dataclass
class TacticalState:
    execution: float = 1.0
    sequencing: float = 1.0
    speed: float = 1.0
    adaptability: float = 1.0
    verification: float = 1.0
    contingency_planning: float = 1.0


class TacticalEngine:

    def __init__(self, state=None):
        self.state = state or TacticalState()

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            allowed = set(
                asdict(TacticalState()).keys()
            )

            data = {
                key: value
                for key, value in data.items()
                if key in allowed
            }

            return cls(
                TacticalState(**data)
            )

        except (
            json.JSONDecodeError,
            TypeError,
            ValueError,
        ):
            return cls()

    def save(self):
        STATE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        STATE_FILE.write_text(
            json.dumps(
                asdict(self.state),
                indent=2,
            )
        )

    def assess(self, objective: str):
        text = objective.lower()

        scores = {
            "execution": 1.0,
            "sequencing": 1.0,
            "speed": 1.0,
            "adaptability": 1.0,
            "verification": 1.0,
            "contingency_planning": 1.0,
        }

        if any(
            word in text
            for word in [
                "execute",
                "implement",
                "build",
                "perform",
            ]
        ):
            scores["execution"] += 1.5

        if any(
            word in text
            for word in [
                "steps",
                "sequence",
                "process",
                "workflow",
            ]
        ):
            scores["sequencing"] += 1.5

        if any(
            word in text
            for word in [
                "fast",
                "quick",
                "urgent",
                "immediate",
            ]
        ):
            scores["speed"] += 1.5

        if any(
            word in text
            for word in [
                "change",
                "dynamic",
                "unexpected",
                "adapt",
            ]
        ):
            scores["adaptability"] += 1.5

        if any(
            word in text
            for word in [
                "test",
                "verify",
                "validate",
                "check",
            ]
        ):
            scores["verification"] += 1.5

        if any(
            word in text
            for word in [
                "failure",
                "backup",
                "fallback",
                "alternative",
            ]
        ):
            scores["contingency_planning"] += 1.5

        return {
            key: round(
                value * getattr(
                    self.state,
                    key,
                ),
                3,
            )
            for key, value in scores.items()
        }

    def plan(self, objective: str):
        scores = self.assess(objective)

        strongest = max(
            scores,
            key=scores.get,
        )

        actions = {
            "execution": "execute the highest-value action",
            "sequencing": "break the objective into ordered steps",
            "speed": "take the fastest safe action",
            "adaptability": "prepare to adjust based on new information",
            "verification": "verify the result before proceeding",
            "contingency_planning": "prepare a fallback path",
        }

        return {
            "objective": objective,
            "tactical_focus": strongest,
            "next_action": actions[strongest],
            "capability_scores": scores,
        }

    def learn(
        self,
        capability: str,
        success: bool,
    ):
        if not hasattr(
            self.state,
            capability,
        ):
            return {
                "success": False,
                "error": "Unknown capability",
            }

        adjustment = (
            0.1
            if success
            else -0.1
        )

        value = getattr(
            self.state,
            capability,
        )

        value = round(
            max(
                0.1,
                min(
                    value + adjustment,
                    10.0,
                ),
            ),
            3,
        )

        setattr(
            self.state,
            capability,
            value,
        )

        self.save()

        return {
            "capability": capability,
            "success": success,
            "new_value": value,
        }

    def status(self):
        return asdict(self.state)
