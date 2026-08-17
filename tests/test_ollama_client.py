from core.llm.ollama_client import OllamaClient


def test_ollama_status():
    client = OllamaClient(
        model="gpt-oss:120b-cloud",
        timeout=30,
    )

    result = client.status()

    assert result["status"] == "ready"
    assert result["available"] is True


def test_ollama_chat():
    client = OllamaClient(
        model="gpt-oss:120b-cloud",
        timeout=120,
    )

    result = client.chat(
        "Reply with exactly: TEST_OK",
        system="You are performing a software test.",
        temperature=0,
    )

    assert result["success"] is True
    assert result["content"]
