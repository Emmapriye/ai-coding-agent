from dataclasses import dataclass, asdict
from pathlib import Path
import json


STATE_FILE = Path("memory/iq_state.json")


@dataclass
class IQState:
    iq: float = 100.0
    experience: float = 0.0
    successful_cycles: int = 0
    failed_cycles: int = 0
    verified_outcomes: int = 0
    mistakes: int = 0
    improvements: int = 0


class IQEngine:

    def __init__(self, state=None):
        self.state = state or IQState()

    @classmethod
    def load(cls):
        if not STATE_FILE.exists():
            return cls()

        try:
            data = json.loads(
                STATE_FILE.read_text()
            )

            allowed = set(
                asdict(IQState()).keys()
            )

            data = {
                key: value
                for key, value in data.items()
                if key in allowed
            }

            return cls(IQState(**data))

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

    def record_cycle(
        self,
        success: bool,
        verified: bool = False,
        mistake: bool = False,
        improvement: bool = False,
    ):
        """
        Update intelligence based on actual system experience.

        Success does not automatically mean a huge IQ increase.
        Verified and repeatable improvements are weighted more heavily.
        """

        if success:
            self.state.successful_cycles += 1
        else:
            self.state.failed_cycles += 1

        if verified:
            self.state.verified_outcomes += 1

        if mistake:
            self.state.mistakes += 1

        if improvement:
            self.state.improvements += 1

        # Experience grows from work performed.
        self.state.experience += 1.0

        # Base learning from successful work.
        change = 0.10 if success else -0.05

        # Verified results are stronger evidence.
        if verified:
            change += 0.20

        # Genuine improvement gets an additional reward.
        if improvement:
            change += 0.15

        # Repeated mistakes reduce intelligence slightly.
        if mistake:
            change -= 0.15

        # Keep IQ within a reasonable model range.
        self.state.iq = round(
            max(
                50.0,
                min(
                    self.state.iq + change,
                    250.0,
                ),
            ),
            2,
        )

        self.save()

        return self.status()

    def learn_from_feedback(
        self,
        success: bool,
        verified: bool = False,
        mistake: bool = False,
        improvement: bool = False,
    ):
        return self.record_cycle(
            success=success,
            verified=verified,
            mistake=mistake,
            improvement=improvement,
        )

    def status(self):
        return asdict(self.state)

    def intelligence_level(self):
        iq = self.state.iq

        if iq < 90:
            return "Developing"

        if iq < 110:
            return "Functional"

        if iq < 130:
            return "Advanced"

        if iq < 150:
            return "Highly Advanced"

        if iq < 180:
            return "Exceptional"

        return "Elite"


if __name__ == "__main__":
    engine = IQEngine.load()

    print("IQ:", engine.state.iq)
    print("Level:", engine.intelligence_level())

    engine.record_cycle(
        success=True,
        verified=True,
        improvement=True,
    )

    print("\nAfter learning:")
    print(engine.status())
    print("Level:", engine.intelligence_level())
