"""The OpenAI-compatible path (OpenAI, Ollama, ...) parsed against a stub client.

This checks our code, not a real Ollama server.
"""
from types import SimpleNamespace

from caveman.providers import OpenAICompatibleProvider


class _StubCompletions:
    def __init__(self):
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        msg = SimpleNamespace(content="2 + 3 = 5\nAnswer: 5")
        usage = SimpleNamespace(prompt_tokens=42, completion_tokens=9)
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)], usage=usage)


def test_openai_compatible_provider_reads_text_and_usage(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    p = OpenAICompatibleProvider("qwen2.5:7b", max_tokens=64)
    stub = _StubCompletions()
    p.client = SimpleNamespace(chat=SimpleNamespace(completions=stub))
    r = p.ask("system text", "What is 2 + 3?")
    assert (r.text.endswith("Answer: 5"), r.input_tokens, r.output_tokens) == (True, 42, 9)
    assert stub.kwargs["messages"][0] == {"role": "system", "content": "system text"}
    assert stub.kwargs["model"] == "qwen2.5:7b"
