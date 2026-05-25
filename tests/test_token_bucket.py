"""
Token bucket rate limiter tests.
Written BEFORE implementation (TDD).
"""
import pytest
from rate_limiter.token_bucket import TokenBucketRateLimiter
from rate_limiter.store import InMemoryStore


@pytest.fixture
def limiter():
    # 3 tokens capacity, refills at 0.3 tokens/sec (3 per 10s window)
    return TokenBucketRateLimiter(limit=3, window_seconds=10, store=InMemoryStore())


def test_allows_burst_up_to_limit(limiter):
    """All tokens can be consumed instantly (burst behaviour)."""
    assert limiter.is_allowed("client_a", now=100.0) is True
    assert limiter.is_allowed("client_a", now=100.0) is True
    assert limiter.is_allowed("client_a", now=100.0) is True


def test_blocks_when_bucket_empty(limiter):
    for _ in range(3):
        limiter.is_allowed("client_a", now=100.0)
    assert limiter.is_allowed("client_a", now=100.0) is False


def test_refills_over_full_window(limiter):
    """After the full window elapses, bucket refills to capacity."""
    for _ in range(3):
        limiter.is_allowed("client_a", now=100.0)
    # 10s elapsed → 3 tokens refilled → ALLOWED
    assert limiter.is_allowed("client_a", now=110.0) is True


def test_partial_refill(limiter):
    """Partial time elapsed → partial refill; second request after still blocked."""
    for _ in range(3):
        limiter.is_allowed("client_a", now=100.0)
    # ~3.4s → 0.3 * 3.4 ≈ 1.02 tokens → exactly 1 request allowed
    assert limiter.is_allowed("client_a", now=103.4) is True
    assert limiter.is_allowed("client_a", now=103.4) is False


def test_independent_clients(limiter):
    for _ in range(4):
        limiter.is_allowed("client_a", now=100.0)
    assert limiter.is_allowed("client_b", now=100.0) is True
