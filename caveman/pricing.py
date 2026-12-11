"""List prices in USD per million tokens.

Source: https://platform.claude.com/docs/en/about-claude/pricing (accessed 2026-12-11).
Prices change. Check the page before quoting a number. Unknown models cost 0 and
are flagged in the report.
"""

PRICES = {
    # model id prefix: (input $/MTok, output $/MTok)
    "claude-haiku-5-5": (0.10, 0.50),   # prompts up to 100k tokens
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-sonnet-4-6": (3.00, 15.00),
}


def price_for(model: str) -> tuple[float, float] | None:
    for prefix, price in PRICES.items():
        if model.startswith(prefix):
            return price
    return None


def cost_usd(input_tokens: int, output_tokens: int, input_price: float, output_price: float) -> float:
    return input_tokens * input_price / 1e6 + output_tokens * output_price / 1e6
