from rich.console import Console
from rich.table import Table

from config.settings import (
    PROJECT_NAME,
    VERSION,
    PERSPECTIVENESS,
    AMBITION,
    PRECISION,
    MEMORY_DIR,
)

from memory.store import MemoryStore
from core.reasoning import ReasoningEngine
from core.critic import Critic
from core.learning import LearningEngine
from core.iq import IQEngine

console = Console()


def main():
    console.print(
        f"[bold]{PROJECT_NAME}[/bold]"
    )
    console.print(f"Version: {VERSION}\n")

    memory = MemoryStore(
        MEMORY_DIR / "memories.json"
    )

    learning = LearningEngine.load()
    iq = IQEngine.load()

    reasoning = ReasoningEngine(
        perspective=PERSPECTIVENESS,
        ambition=AMBITION,
        precision=PRECISION,
    )

    critic = Critic()

    context = (
        "Determine the safest and most useful "
        "next action for improving the AI system."
    )

    memory.remember(
        "observation",
        context,
    )

    options = [
        "Research the problem",
        "Analyze available information",
        "Build the next component",
        "Test and validate the system",
        "Improve the existing architecture",
    ]

    decisions = reasoning.rank(
        options,
        context,
    )

    table = Table(
        title="Decision Analysis"
    )

    table.add_column("Option")
    table.add_column("Perspective")
    table.add_column("Ambition")
    table.add_column("Precision")
    table.add_column("Risk")
    table.add_column("Score")

    for item in decisions:
        table.add_row(
            item["option"],
            str(item["perspective"]),
            str(item["ambition"]),
            str(item["precision"]),
            str(item["risk"]),
            str(item["score"]),
        )

    console.print(table)

    best = decisions[0]

    critique = critic.review(
        best,
        decisions,
    )

    memory.remember(
        "decision",
        {
            "selected": best["option"],
            "score": best["score"],
            "critique": critique,
        },
    )

    console.print(
        f"\n[bold]Selected:[/bold] "
        f"{best['option']}"
    )

    console.print(
        f"[bold]Score:[/bold] "
        f"{best['score']}"
    )

    if critique["approved"]:
        console.print(
            "[bold]Critic:[/bold] Decision passed review."
        )
    else:
        console.print(
            "[bold]Critic warnings:[/bold]"
        )

        for warning in critique["warnings"]:
            console.print(f"  • {warning}")


if __name__ == "__main__":
    main()
