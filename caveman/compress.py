"""The three prompt styles we compare.

normal          - plain instructions, plain question
caveman_answer  - ask the model to ANSWER like a caveman (output compression)
caveman_prompt  - squash the QUESTION into caveman words (input compression)
"""
import re

ANSWER_FORMAT = "End with a final line: Answer: <number>"

SYSTEM_NORMAL = f"You are a helpful assistant. Solve the math problem step by step. {ANSWER_FORMAT}"

# Modelled on the popular "caveman" skill: drop filler, keep numbers and facts.
SYSTEM_CAVEMAN_ANSWER = (
    "Talk like caveman. Few words. No filler, no pleasantries, no full sentences. "
    "Keep every number and math step that matters. " + ANSWER_FORMAT
)

# Small words a "caveman" drops. Numbers, units, names and question words stay.
FILLER = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "am",
    "of", "to", "for", "at", "by", "on", "in", "into", "from", "with", "as",
    "that", "this", "these", "those", "it", "its", "it's", "there", "their",
    "and", "then", "so", "very", "just", "also", "some", "does", "do", "did",
    "has", "have", "had", "will", "would", "can", "could", "her", "his", "she",
    "he", "they", "them", "which", "who", "if",
}

_TOKEN = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?|[A-Za-z']+|[?]")


def compress_prompt(text: str) -> str:
    """Deterministically squash text into caveman style.

    Keeps numbers (with $ and %), content words and question marks.
    Drops articles, auxiliaries, pronouns and most prepositions.
    """
    kept = []
    for tok in _TOKEN.findall(text):
        if tok.lower() in FILLER:
            continue
        kept.append(tok)
    return " ".join(kept).replace(" ?", "?")


def build_messages(style: str, question: str) -> tuple[str, str]:
    """Return (system_prompt, user_message) for a style."""
    if style == "normal":
        return SYSTEM_NORMAL, question
    if style == "caveman_answer":
        return SYSTEM_CAVEMAN_ANSWER, question
    if style == "caveman_prompt":
        # Only the question is squashed. The answer-format line stays readable
        # so grading is fair across styles.
        return SYSTEM_NORMAL, compress_prompt(question)
    raise ValueError(f"unknown style: {style}")


STYLES = ("normal", "caveman_answer", "caveman_prompt")
