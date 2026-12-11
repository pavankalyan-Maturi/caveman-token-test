"""The worked example from the video: one step of a coding agent.

Shows why a 65% cut in OUTPUT tokens is only a single-digit cut in the BILL
when most of what you pay for is INPUT.
"""
import argparse

from .pricing import cost_usd


def agent_step(input_tokens=20_000, output_tokens=500, input_price=2.0, output_price=10.0,
               output_cut=0.65, cached_share=0.0, cache_read_multiplier=0.1):
    """Cost of one agent step before and after a change.

    output_cut: fraction of output tokens removed (caveman mode).
    cached_share: fraction of input tokens read from the prompt cache.
    """
    before = cost_usd(input_tokens, output_tokens, input_price, output_price)
    cached = input_tokens * cached_share
    fresh = input_tokens - cached
    after_input = cost_usd(fresh, 0, input_price, 0) + cost_usd(cached, 0, input_price * cache_read_multiplier, 0)
    after_output = cost_usd(0, output_tokens * (1 - output_cut), 0, output_price)
    after = after_input + after_output
    return {
        "before_usd": before,
        "input_share_before": cost_usd(input_tokens, 0, input_price, 0) / before,
        "after_usd": after,
        "saving_pct": (before - after) / before * 100,
    }


def main():
    p = argparse.ArgumentParser(description="Cost of one agent step, before and after.")
    p.add_argument("--input-tokens", type=int, default=20_000)
    p.add_argument("--output-tokens", type=int, default=500)
    p.add_argument("--input-price", type=float, default=2.0, help="$ per million input tokens")
    p.add_argument("--output-price", type=float, default=10.0, help="$ per million output tokens")
    p.add_argument("--cache-read", type=float, default=0.1,
                   help="cache read price as a fraction of the input price (0.1 on most Claude models, "
                        "0.05 on Claude Sonnet 5.5 and Opus 5.5)")
    a = p.parse_args()
    print(f"One agent step: {a.input_tokens:,} tokens in, {a.output_tokens:,} out "
          f"(${a.input_price}/M in, ${a.output_price}/M out)\n")
    rows = [
        ("Caveman answers (65% fewer output tokens)", dict(output_cut=0.65)),
        ("Prompt caching (90% of input read from cache)", dict(output_cut=0.0, cached_share=0.9)),
        ("Both", dict(output_cut=0.65, cached_share=0.9)),
    ]
    base = agent_step(a.input_tokens, a.output_tokens, a.input_price, a.output_price, output_cut=0.0)
    print(f"{'Change':<48}{'Cost/step':>12}{'Saving':>9}")
    print(f"{'Nothing (baseline)':<48}{'$' + format(base['before_usd'], '.4f'):>12}{'0.0%':>9}")
    for label, kw in rows:
        r = agent_step(a.input_tokens, a.output_tokens, a.input_price, a.output_price,
                       cache_read_multiplier=a.cache_read, **kw)
        print(f"{label:<48}{'$' + format(r['after_usd'], '.4f'):>12}{format(r['saving_pct'], '.1f') + '%':>9}")
    print(f"\nInput is {base['input_share_before']:.0%} of the baseline cost.")
    print(f"Caching assumes cache reads at {a.cache_read:g}x the input price and ignores the one-time cache write (1.25x).")
    if a.cache_read == 0.1:
        print("Claude Sonnet 5.5 and Opus 5.5 charge 0.05x for cache reads; try --cache-read 0.05.")


if __name__ == "__main__":
    main()
