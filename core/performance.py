from dataclasses import dataclass, asdict
from pathlib import Path
import json


STATE_FILE = Path("memory/performance_state.json")


@dataclass
class PerformanceState:
    total_cycles: int = 0
    successful_cycles: int = 0
    failed_cycles: int = 0
    verified_cycles: int = 0
    improvements: int = 0
    success_rate: float = 0.0
    verification_rate: float = 0.0
    improvement_rate: float = 0.0


class PerformanceEngine:

    def __init__(self, state=None):
        self.state = state or PerformanceState()

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            allowed = set(
                asdict(PerformanceState()).keys()
            )

            data = {
                key: value
                for key, value in data.items()
                if key in allowed
            }

            return cls(
                PerformanceState(**data)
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

    def record(
        self,
        success: bool,
        verified: bool = False,
        improvement: bool = False,
    ):
        self.state.total_cycles += 1

        if success:
            self.state.successful_cycles += 1
        else:
            self.state.failed_cycles += 1

        if verified:
            self.state.verified_cycles += 1

        if improvement:
            self.state.improvements += 1

        total = self.state.total_cycles

        self.state.success_rate = round(
            self.state.successful_cycles / total,
            4,
        )

        self.state.verification_rate = round(
            self.state.verified_cycles / total,
            4,
        )

        self.state.improvement_rate = round(
            self.state.improvements / total,
            4,
        )

        self.save()

        return self.status()

    def status(self):
        return asdict(self.state)

    def score(self):
        """
        Overall performance score.

        Success, verification and improvement
        are weighted separately.
        """

        score = (
            self.state.success_rate * 0.40
            + self.state.verification_rate * 0.35
            + self.state.improvement_rate * 0.25
        )

        return round(
            score,
            4,
        )


if __name__ == "__main__":
    engine = PerformanceEngine.load()

    print("Performance:", engine.status())
    print("Score:", engine.score())

    result = engine.record(
        success=True,
        verified=True,
        improvement=True,
    )

    print("\nAfter recording:")
    print(result)
    print("Score:", engine.score())
