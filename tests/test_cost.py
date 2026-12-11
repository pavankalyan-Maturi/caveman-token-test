import pytest

from caveman.bill import agent_step
from caveman.pricing import cost_usd, price_for


def test_video_worked_example_numbers():
    # 20,000 in / 500 out at $2 / $10 per million: the numbers said on camera.
    base = agent_step(output_cut=0.0)
    assert base["before_usd"] == pytest.approx(0.045)
    assert base["input_share_before"] == pytest.approx(0.889, abs=1e-3)
    cave = agent_step(output_cut=0.65)
    assert cave["saving_pct"] == pytest.approx(7.2, abs=0.05)


def test_caching_example():
    cached = agent_step(output_cut=0.0, cached_share=0.9)
    assert cached["after_usd"] == pytest.approx(0.0126)
    both = agent_step(output_cut=0.65, cached_share=0.9)
    assert both["saving_pct"] == pytest.approx(79.2, abs=0.05)


def test_caching_at_sonnet_5_5_cache_rate():
    # Sonnet 5.5 cache reads are $0.10 per million, 0.05x its $2 input price.
    cached = agent_step(output_cut=0.0, cached_share=0.9, cache_read_multiplier=0.05)
    assert cached["after_usd"] == pytest.approx(0.0108)
    assert cached["saving_pct"] == pytest.approx(76.0, abs=0.05)


def test_prices_and_cost():
    assert price_for("claude-haiku-5-5") == (0.10, 0.50)
    assert price_for("claude-sonnet-5-5-20261001") == (2.0, 10.0)
    assert price_for("llama3.2") is None
    assert cost_usd(1_000_000, 1_000_000, 2.0, 10.0) == pytest.approx(12.0)
