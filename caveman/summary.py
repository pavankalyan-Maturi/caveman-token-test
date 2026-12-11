"""Combine every results file into one table per model (all repeats pooled).

Usage: python -m caveman.summary [results_dir]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from .report import LABELS, summarise

# GSM8K test row 1309 has a wrong gold answer in the original dataset:
# its worked solution adds 400 where Sarah's 300 belongs (true total is 2180, label says 2280).
# We keep the label as published and only flag it here.
KNOWN_BAD_LABELS = {"gsm8k-test-1309"}


def load(results_dir: str) -> dict[str, list[list[dict]]]:
    runs = defaultdict(list)
    # Only the numbered experiment runs (e.g. claude-haiku-5-5_run1.jsonl). A quick local test
    # run writes latest_run.jsonl, which has a different size and must not be pooled in.
    for f in sorted(Path(results_dir).glob("*_run[0-9]*.jsonl")):
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        recs = [r for r in recs if "style" in r]
        if recs:
            runs[recs[0]["model"]].append(recs)
    return runs


def pooled_table(runs: list[list[dict]]) -> dict:
    """Per style: totals over all repeats, plus the spread of output tokens per run."""
    per_run = [summarise(r)["styles"] for r in runs]
    out = {}
    for style in LABELS:
        rows = [p[style] for p in per_run if style in p]
        if not rows:
            continue
        out[style] = {
            "runs": len(rows),
            "answers": sum(r["n"] for r in rows),
            "correct": sum(r["correct"] for r in rows),
            "input_tokens": sum(r["input_tokens"] for r in rows),
            "output_tokens": sum(r["output_tokens"] for r in rows),
            "out_min": min(r["output_tokens"] for r in rows),
            "out_max": max(r["output_tokens"] for r in rows),
            "cost_usd": sum(r["cost_usd"] or 0 for r in rows),
        }
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results_dir", nargs="?", default="results")
    a = p.parse_args()
    runs = load(a.results_dir)
    if not runs:
        print(f"No results in {a.results_dir}/")
        return
    for model, model_runs in runs.items():
        t = pooled_table(model_runs)
        base = t["normal"]
        print(f"\n{model}: {len(model_runs)} run(s), {base['answers'] // len(model_runs)} questions per style per run")
        head = f"{'Style':<36}{'Accuracy':>10}{'Out tok/run (range)':>22}{'Output':>9}{'Cost':>9}"
        print(head)
        print("-" * len(head))
        for style, v in t.items():
            avg = v["output_tokens"] / v["runs"]
            rng = f"{avg:,.0f} ({v['out_min']:,}-{v['out_max']:,})"
            dout = (v["output_tokens"] - base["output_tokens"]) / base["output_tokens"] * 100
            dcost = (v["cost_usd"] - base["cost_usd"]) / base["cost_usd"] * 100 if base["cost_usd"] else 0
            print(f"{LABELS[style]:<36}{v['correct']:>5}/{v['answers']:<4}{rng:>22}{dout:>+8.0f}%{dcost:>+8.0f}%")
    print("\nOutput and Cost columns are the change against Normal.")
    print(f"Note: {', '.join(sorted(KNOWN_BAD_LABELS))} has a wrong gold label in GSM8K itself, "
          "so every style 'misses' it once per run.")


if __name__ == "__main__":
    main()
