from dataclasses import dataclass, asdict
from pathlib import Path
import json


STATE_FILE = Path("memory/smartness_state.json")


@dataclass
class SmartnessState:
    reasoning: float = 1.0
    pattern_recognition: float = 1.0
    problem_solving: float = 1.0
    adaptability: float = 1.0
    judgment: float = 1.0
    learning: float = 1.0


class SmartnessEngine:

    def __init__(self, state=None):
        self.state = state or SmartnessState()

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            allowed = set(
                asdict(SmartnessState()).keys()
            )

            data = {
                key: value
                for key, value in data.items()
                if key in allowed
            }

            return cls(
                SmartnessState(**data)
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

    def assess(self, situation: str):
        text = situation.lower()

        scores = {
            "reasoning": 1.0,
            "pattern_recognition": 1.0,
            "problem_solving": 1.0,
            "adaptability": 1.0,
            "judgment": 1.0,
            "learning": 1.0,
        }

        reasoning_words = [
            "reason",
            "logic",
            "why",
            "cause",
            "understand",
            "analyze",
        ]

        pattern_words = [
            "pattern",
            "trend",
            "history",
            "similar",
            "repeat",
            "signal",
        ]

        problem_words = [
            "problem",
            "solve",
            "fix",
            "build",
            "improve",
            "challenge",
        ]

        adaptation_words = [
            "uncertain",
            "change",
            "dynamic",
            "unexpected",
            "adapt",
            "new information",
        ]

        judgment_words = [
            "risk",
            "trade-off",
            "decision",
            "choose",
            "priority",
            "safe",
        ]

        learning_words = [
            "learn",
            "feedback",
            "mistake",
            "failure",
            "improve",
            "experience",
        ]

        for word in reasoning_words:
            if word in text:
                scores["reasoning"] += 0.5

        for word in pattern_words:
            if word in text:
                scores["pattern_recognition"] += 0.5

        for word in problem_words:
            if word in text:
                scores["problem_solving"] += 0.5

        for word in adaptation_words:
            if word in text:
                scores["adaptability"] += 0.5

        for word in judgment_words:
            if word in text:
                scores["judgment"] += 0.5

        for word in learning_words:
            if word in text:
                scores["learning"] += 0.5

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

    def choose_strategy(self, situation: str):
        scores = self.assess(situation)

        strongest = max(
            scores,
            key=scores.get,
        )

        strategies = {
            "reasoning":
                "analyze causes, constraints and consequences before acting",

            "pattern_recognition":
                "compare the situation with known patterns and signals",

            "problem_solving":
                "decompose the problem into smaller solvable parts",

            "adaptability":
                "maintain multiple possible paths and adapt to new evidence",

            "judgment":
                "compare benefits, risks and trade-offs before choosing",

            "learning":
                "use feedback and previous outcomes to improve the decision",
        }

        return {
            "situation": situation,
            "smartness_focus": strongest,
            "recommended_approach": strategies[strongest],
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
