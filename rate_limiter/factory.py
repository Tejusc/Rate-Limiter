from .sliding_window import SlidingWindowRateLimiter
from .fixed_window import FixedWindowRateLimiter
from .token_bucket import TokenBucketRateLimiter
from .store import InMemoryStore

ALGORITHMS = {
    "sliding_window": SlidingWindowRateLimiter,
    "fixed_window": FixedWindowRateLimiter,
    "token_bucket": TokenBucketRateLimiter,
}


def create_rate_limiter(algorithm: str, limit: int, window_seconds: float, store=None):
    """Factory: instantiate a rate limiter by algorithm name."""
    if algorithm not in ALGORITHMS:
        raise ValueError(
            f"Unknown algorithm '{algorithm}'. Choose from: {list(ALGORITHMS)}"
        )
    return ALGORITHMS[algorithm](
        limit=limit,
        window_seconds=window_seconds,
        store=store or InMemoryStore(),
    )
