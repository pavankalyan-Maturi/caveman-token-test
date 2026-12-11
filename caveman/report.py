"""Summarise a results file: tokens, cost and accuracy per style."""
import argparse
import json
from pathlib import Path

from .compress import STYLES
from .pricing import cost_usd, price_for

LABELS = {
    "normal": "Normal",
    "caveman_answer": "Caveman answer (output squashed)",
    "caveman_prompt": "Caveman prompt (input squashed)",
}


def summarise(records: list[dict]) -> dict:
    model = records[0]["model"] if records else ""
    price = price_for(model)
    out = {}
    for style in STYLES:
        rows = [r for r in records if r["style"] == style]
        if not rows:
            continue
        tin = sum(r["input_tokens"] for r in rows)
        tout = sum(r["output_tokens"] for r in rows)
        out[style] = {
            "n": len(rows),
            "correct": sum(r["correct"] for r in rows),
            "input_tokens": tin,
            "output_tokens": tout,
            "cost_usd": cost_usd(tin, tout, *price) if price else None,
        }
    return {"model": model, "priced": price is not None, "styles": out}


def _pct(new, old):
    return "-" if not old else f"{(new - old) / old * 100:+.0f}%"


def print_report(records: list[dict]) -> None:
    s = summarise(records)
    styles = s["styles"]
    base = styles.get("normal")
    print(f"Model: {s['model']}   Questions per style: {base['n'] if base else '?'}")
    head = f"{'Style':<36}{'Accuracy':>10}{'In tok':>9}{'Out tok':>9}{'Out vs normal':>15}{'Cost':>11}{'Cost vs normal':>16}"
    print(head)
    print("-" * len(head))
    for style, v in styles.items():
        acc = f"{v['correct']}/{v['n']}"
        cost = f"${v['cost_usd']:.4f}" if v["cost_usd"] is not None else "n/a"
        out_delta = _pct(v["output_tokens"], base["output_tokens"]) if base else "-"
        cost_delta = _pct(v["cost_usd"], base["cost_usd"]) if base and v["cost_usd"] is not None else "-"
        print(f"{LABELS[style]:<36}{acc:>10}{v['input_tokens']:>9,}{v['output_tokens']:>9,}{out_delta:>15}{cost:>11}{cost_delta:>16}")
    if not s["priced"]:
        print("\n(No list price known for this model, so cost is not shown. Tokens are still real.)")
    print("\nToken counts are the provider's own usage numbers. Default sampling (current Claude models do not accept temperature), so compare across repeats.")


def main():
    p = argparse.ArgumentParser(description="Summarise a results file.")
    p.add_argument("results", nargs="?", default="results/latest_run.jsonl")
    a = p.parse_args()
    records = [json.loads(l) for l in Path(a.results).read_text().splitlines() if l.strip()]
    print_report(records)


if __name__ == "__main__":
    main()
