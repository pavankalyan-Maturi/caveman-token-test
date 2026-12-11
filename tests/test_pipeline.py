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


def test_summary_pools_repeats(tmp_path):
    from caveman.summary import load, pooled_table

    for i in (1, 2):
        run("fake", "claude-haiku-5-5", "data/gsm8k_sample30.jsonl", 2, str(tmp_path / f"m_run{i}.jsonl"))
    runs = load(str(tmp_path))
    t = pooled_table(runs["claude-haiku-5-5"])
    assert t["normal"]["runs"] == 2 and t["normal"]["answers"] == 4
    assert t["caveman_answer"]["output_tokens"] < t["normal"]["output_tokens"]


def test_summary_ignores_latest_run_file(tmp_path):
    from caveman.summary import load

    run("fake", "claude-haiku-5-5", "data/gsm8k_sample30.jsonl", 2, str(tmp_path / "m_run1.jsonl"))
    run("fake", "claude-haiku-5-5", "data/gsm8k_sample30.jsonl", 3, str(tmp_path / "latest_run.jsonl"))
    runs = load(str(tmp_path))
    assert len(runs["claude-haiku-5-5"]) == 1
