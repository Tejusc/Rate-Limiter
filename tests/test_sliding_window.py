"""
Sliding window rate limiter tests.
Written BEFORE implementation (TDD).
"""
import pytest
from rate_limiter.sliding_window import SlidingWindowRateLimiter
from rate_limiter.store import InMemoryStore


@pytest.fixture
def limiter():
    return SlidingWindowRateLimiter(limit=3, window_seconds=10, store=InMemoryStore())


# ── Happy path ──────────────────────────────────────────────────────────────

def test_allows_requests_within_limit(limiter):
    assert limiter.is_allowed("client_a", now=100.0) is True
    assert limiter.is_allowed("client_a", now=101.0) is True
    assert limiter.is_allowed("client_a", now=102.0) is True


# ── Limit enforcement ────────────────────────────────────────────────────────

def test_blocks_request_exceeding_limit(limiter):
    for t in [100.0, 101.0, 102.0]:
        limiter.is_allowed("client_a", now=t)
    assert limiter.is_allowed("client_a", now=103.0) is False


# ── Window expiry ────────────────────────────────────────────────────────────

def test_allows_after_oldest_timestamp_expires(limiter):
    """After window slides past the earliest requests, count drops and new request is allowed."""
    for t in [100.0, 101.0, 102.0]:
        limiter.is_allowed("client_a", now=t)
    # At t=111: cutoff=101 (strict >), timestamps 100 and 101 are pruned.
    # Remaining in window: [102]. Adding 111 → count=2 → ALLOWED.
    assert limiter.is_allowed("client_a", now=111.0) is True


# ── Sliding vs fixed window boundary burst ───────────────────────────────────

def test_no_boundary_burst(limiter):
    """
    Fixed window allows 2x limit at a window boundary; sliding window must not.
    3 requests near end of one window, then immediately 1 more still within 10s.
    """
    for t in [95.0, 96.0, 97.0]:
        limiter.is_allowed("client_a", now=t)
    # At t=100: cutoff=90, all three prior timestamps still in window → count=4 → DENIED
    assert limiter.is_allowed("client_a", now=100.0) is False


# ── Client isolation ─────────────────────────────────────────────────────────

def test_independent_clients(limiter):
    """Exhausting client_a's quota must not affect client_b."""
    for t in [100.0, 101.0, 102.0, 103.0]:
        limiter.is_allowed("client_a", now=t)
    assert limiter.is_allowed("client_b", now=100.0) is True


# ── check() helper ───────────────────────────────────────────────────────────

def test_check_returns_result_dict(limiter):
    result = limiter.check("client_a")
    assert "allowed" in result
    assert result["limit"] == 3
    assert result["client_id"] == "client_a"
