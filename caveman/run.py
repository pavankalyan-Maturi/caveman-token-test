"""Run every question in every style and save one JSON line per call."""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from .compress import STYLES, build_messages
from .grade import extract_number, is_correct
from .providers import make_provider
from .report import print_report


def load_questions(path: str, n: int):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    return rows[:n]


def run(provider_name: str, model: str, data: str, n: int, out: str, max_tokens: int = 1024) -> list[dict]:
    provider = make_provider(provider_name, model, max_tokens)
    questions = load_questions(data, n)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    records = []
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(out, "w") as f:
        for i, q in enumerate(questions, 1):
            for style in STYLES:
                system, user = build_messages(style, q["question"])
                t0 = time.time()
                reply = provider.ask(system, user)
                rec = {
                    "run_started": started,
                    "provider": provider_name,
                    "model": model,
                    "id": q["id"],
                    "style": style,
                    "user_message": user,
                    "answer_text": reply.text,
                    "extracted": extract_number(reply.text),
                    "gold": q["answer"],
                    "correct": is_correct(reply.text, q["answer"]),
                    "input_tokens": reply.input_tokens,
                    "output_tokens": reply.output_tokens,
                    "seconds": round(time.time() - t0, 2),
                }
                f.write(json.dumps(rec) + "\n")
                records.append(rec)
            print(f"  question {i}/{len(questions)} done", flush=True)
    return records


def main():
    p = argparse.ArgumentParser(description="Does caveman mode save tokens? Run the test.")
    p.add_argument("--provider", choices=["anthropic", "openai", "fake"], default="anthropic")
    p.add_argument("--model", default="claude-haiku-5-5")
    p.add_argument("--data", default="data/gsm8k_sample30.jsonl")
    p.add_argument("-n", type=int, default=30, help="number of questions")
    p.add_argument("--max-tokens", type=int, default=1024)
    p.add_argument("--out", default="results/latest_run.jsonl")
    a = p.parse_args()
    print(f"Running {a.n} questions x {len(STYLES)} styles on {a.provider}:{a.model}")
    records = run(a.provider, a.model, a.data, a.n, a.out, a.max_tokens)
    print(f"Saved {len(records)} calls to {a.out}\n")
    print_report(records)


if __name__ == "__main__":
    main()
