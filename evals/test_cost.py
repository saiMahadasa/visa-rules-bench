"""Tests for models.cost. Run: python evals/test_cost.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_ai.model import ModelUsage  # noqa: E402

from models import MODELS, cost  # noqa: E402


def test_cache_write_priced_at_input():
    price = MODELS["gpt-6.1-sol"]["price"]  # $2 input, $0.10 cache read, $10 output per 1M
    u = ModelUsage(input_tokens=3, output_tokens=81, total_tokens=1922, input_tokens_cache_write=1838)
    assert abs(cost(price, u) - (3 * 2 + 1838 * 2 + 81 * 10) / 1e6) < 1e-12  # the 2026-12-05 test call: $0.00449
    u = ModelUsage(input_tokens=100, output_tokens=10, total_tokens=1110, input_tokens_cache_read=1000)
    assert abs(cost(price, u) - (100 * 2 + 1000 * 0.10 + 10 * 10) / 1e6) < 1e-12
    assert abs(cost(dict(price, cache_write=2.5), ModelUsage(input_tokens=0, output_tokens=0, total_tokens=4,
                                                             input_tokens_cache_write=4)) - 4 * 2.5 / 1e6) < 1e-12
    assert cost(None, u) == 0.0


if __name__ == "__main__":
    test_cache_write_priced_at_input()
    print("all 1 tests passed")
