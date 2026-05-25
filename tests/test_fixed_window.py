"""
Fixed window rate limiter tests.
Written BEFORE implementation (TDD).
"""
import pytest
from rate_limiter.fixed_window import FixedWindowRateLimiter
from rate_limiter.store import InMemoryStore


@pytest.fixture
def limiter():
    return FixedWindowRateLimiter(limit=3, window_seconds=10, store=InMemoryStore())


def test_allows_within_limit(limiter):
    assert limiter.is_allowed("client_a", now=100.0) is True
    assert limiter.is_allowed("client_a", now=101.0) is True
    assert limiter.is_allowed("client_a", now=102.0) is True


def test_blocks_over_limit(limiter):
    for t in [100.0, 101.0, 102.0]:
        limiter.is_allowed("client_a", now=t)
    assert limiter.is_allowed("client_a", now=103.0) is False


def test_resets_on_new_window(limiter):
    """Counter resets when the clock crosses a window boundary."""
    for t in [100.0, 101.0, 102.0]:
        limiter.is_allowed("client_a", now=t)
    # window_id for t=110 is int(110/10)=11; fresh counter → ALLOWED
    assert limiter.is_allowed("client_a", now=110.0) is True


def test_independent_clients(limiter):
    for _ in range(4):
        limiter.is_allowed("client_a", now=100.0)
    assert limiter.is_allowed("client_b", now=100.0) is True
