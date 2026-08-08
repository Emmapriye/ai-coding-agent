from dataclasses import dataclass, asdict
from pathlib import Path
import json


STATE_FILE = Path("memory/strategic_state.json")


@dataclass
class StrategicState:
    vision: float = 1.0
    opportunity_detection: float = 1.0
    resource_management: float = 1.0
    prioritization: float = 1.0
    long_term_reasoning: float = 1.0
    risk_management: float = 1.0


class StrategicEngine:

    def __init__(self, state=None):
        self.state = state or StrategicState()

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            allowed = set(
                asdict(StrategicState()).keys()
            )

            data = {
                key: value
                for key, value in data.items()
                if key in allowed
            }

            return cls(
                StrategicState(**data)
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
            "vision": 1.0,
            "opportunity_detection": 1.0,
            "resource_management": 1.0,
            "prioritization": 1.0,
            "long_term_reasoning": 1.0,
            "risk_management": 1.0,
        }

        if any(
            word in text
            for word in [
                "future",
                "long-term",
                "growth",
                "goal",
                "vision",
            ]
        ):
            scores["vision"] += 1.5
            scores["long_term_reasoning"] += 1.5

        if any(
            word in text
            for word in [
                "opportunity",
                "potential",
                "market",
                "advantage",
            ]
        ):
            scores["opportunity_detection"] += 1.5

        if any(
            word in text
            for word in [
                "limited",
                "budget",
                "resources",
                "time",
            ]
        ):
            scores["resource_management"] += 1.5

        if any(
            word in text
            for word in [
                "priority",
                "important",
                "best",
                "choose",
            ]
        ):
            scores["prioritization"] += 1.5

        if any(
            word in text
            for word in [
                "risk",
                "danger",
                "uncertain",
                "loss",
            ]
        ):
            scores["risk_management"] += 1.5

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

    def formulate(self, objective: str):
        scores = self.assess(objective)

        strongest = max(
            scores,
            key=scores.get,
        )

        strategies = {
            "vision": "define the desired future state",
            "opportunity_detection": "identify the highest-value opportunity",
            "resource_management": "allocate resources efficiently",
            "prioritization": "rank objectives by importance",
            "long_term_reasoning": "optimize for sustainable progress",
            "risk_management": "reduce unacceptable downside",
        }

        return {
            "objective": objective,
            "strategic_focus": strongest,
            "strategy": strategies[strongest],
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
