"""Thin wrappers that return (text, input_tokens, output_tokens).

Token counts come from the provider's own usage report, not from an estimate.
"""
import os
from dataclasses import dataclass


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


class AnthropicProvider:
    """Claude via the official SDK. Needs ANTHROPIC_API_KEY."""

    def __init__(self, model: str, max_tokens: int = 1024):
        import anthropic

        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens

    def ask(self, system: str, user: str) -> Reply:
        kwargs = dict(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            temperature=0,
        )
        try:
            # Thinking tokens are billed as output. Turn thinking off so we only
            # measure the visible answer, where caveman mode acts.
            msg = self.client.messages.create(thinking={"type": "disabled"}, **kwargs)
        except Exception as err:  # some models reject the field
            if "thinking" not in str(err).lower():
                raise
            msg = self.client.messages.create(**kwargs)
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        return Reply(text, msg.usage.input_tokens, msg.usage.output_tokens)


class OpenAICompatibleProvider:
    """Any OpenAI-compatible endpoint: OpenAI, Groq, or a local Ollama server.

    Set OPENAI_BASE_URL (e.g. http://localhost:11434/v1 for Ollama) and OPENAI_API_KEY
    (any non-empty string for Ollama).
    """

    def __init__(self, model: str, max_tokens: int = 1024):
        from openai import OpenAI

        self.client = OpenAI(
            base_url=os.environ.get("OPENAI_BASE_URL"),
            api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
        )
        self.model = model
        self.max_tokens = max_tokens

    def ask(self, system: str, user: str) -> Reply:
        resp = self.client.chat.completions.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=0,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        u = resp.usage
        return Reply(resp.choices[0].message.content or "", u.prompt_tokens, u.completion_tokens)


class FakeProvider:
    """Offline stand-in used only by the tests. It is never used for reported results."""

    def ask(self, system: str, user: str) -> Reply:
        words = len(system.split()) + len(user.split())
        terse = "caveman" in system.lower()
        body = "x * 2 = 10. Answer: 10" if terse else "First we compute the value step by step. So x * 2 = 10.\nAnswer: 10"
        return Reply(body, words, len(body.split()))


def make_provider(name: str, model: str, max_tokens: int = 1024):
    if name == "anthropic":
        return AnthropicProvider(model, max_tokens)
    if name == "openai":
        return OpenAICompatibleProvider(model, max_tokens)
    if name == "fake":
        return FakeProvider()
    raise ValueError(f"unknown provider: {name}")
