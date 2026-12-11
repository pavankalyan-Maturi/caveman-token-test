import json

from caveman.report import summarise
from caveman.run import run


def test_end_to_end_with_fake_provider(tmp_path):
    out = tmp_path / "run.jsonl"
    records = run("fake", "claude-haiku-5-5", "data/gsm8k_sample30.jsonl", 3, str(out))
    assert len(records) == 9
    lines = [json.loads(l) for l in out.read_text().splitlines()]
    assert {r["style"] for r in lines} == {"normal", "caveman_answer", "caveman_prompt"}
    s = summarise(lines)["styles"]
    # caveman answers are shorter; squashed prompts send fewer input tokens
    assert s["caveman_answer"]["output_tokens"] < s["normal"]["output_tokens"]
    assert s["caveman_prompt"]["input_tokens"] < s["normal"]["input_tokens"]
    assert s["normal"]["cost_usd"] > 0


def test_dataset_is_the_fixed_sample():
    rows = [json.loads(l) for l in open("data/gsm8k_sample30.jsonl")]
    assert len(rows) == 30
    assert all(r["answer"].lstrip("-").replace(".", "").isdigit() for r in rows)
