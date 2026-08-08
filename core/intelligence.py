from dataclasses import dataclass, field
from typing import Any


@dataclass
class Intelligence:
    name: str = "Core Intelligence"
    perspective: float = 0.0
    ambition: float = 0.0
    precision: float = 0.0
    memory: list[dict[str, Any]] = field(default_factory=list)

    def observe(self, situation: str) -> dict[str, Any]:
        observation = {
            "situation": situation,
            "perspective": self.perspective,
            "ambition": self.ambition,
            "precision": self.precision,
        }

        self.memory.append(observation)
        return observation

    def evaluate(self, options: list[str]) -> list[dict[str, Any]]:
        results = []

        for option in options:
            score = (
                self.perspective
                + self.ambition
                + self.precision
            )

            results.append({
                "option": option,
                "score": score,
            })

        return sorted(
            results,
            key=lambda x: x["score"],
            reverse=True,
        )


if __name__ == "__main__":
    intelligence = Intelligence(
        perspective=1.0,
        ambition=1.0,
        precision=1.0,
    )

    print(intelligence.observe("System initialization"))

    print(
        intelligence.evaluate([
            "Build",
            "Analyze",
            "Research",
        ])
    )
