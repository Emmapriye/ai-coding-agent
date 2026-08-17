from pathlib import Path
from core.coding_agent.agent import CodingAgent


def test_coding_agent_status():
    agent = CodingAgent(
        project_root="~/Projects/ai",
        model="gpt-oss:120b-cloud",
    )

    result = agent.status()

    assert result["agent"] == "ready"
    assert result["llm"]["status"] == "ready"
    assert result["llm"]["available"] is True
    assert result["project"]["files"] > 0


def test_find_relevant_files():
    agent = CodingAgent(
        project_root="~/Projects/ai",
        model="gpt-oss:120b-cloud",
    )

    files = agent.find_relevant_files(
        ["orchestrator", "ollama", "coding_agent"],
        max_files=20,
    )

    assert files
    assert any("orchestrator" in path for path in files)


def test_build_context():
    agent = CodingAgent(
        project_root="~/Projects/ai",
        model="gpt-oss:120b-cloud",
    )

    context = agent.build_context()

    assert "PROJECT ROOT:" in context
    assert str(Path("~/Projects/ai").expanduser().resolve()) in context
    assert "PROJECT TREE:" in context
