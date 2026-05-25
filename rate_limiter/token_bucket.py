import time

from .base import RateLimiter
from .store import Store, InMemoryStore


class TokenBucketRateLimiter(RateLimiter):
    """
    Tokens accumulate up to `limit` at rate = limit/window_seconds tokens per second.
    Allows controlled bursting up to capacity; smooths traffic over time.
    Trade-off: fractional token state must be stored (slightly more complex than counters).
    """

    def __init__(self, limit: int, window_seconds: float, store: Store = None):
        super().__init__(limit, window_seconds)
        self._refill_rate = limit / window_seconds  # tokens per second
        self._store = store or InMemoryStore()

    def is_allowed(self, client_id: str, now: float = None) -> bool:
        now = now or time.time()
        state = self._store.get_dict(client_id)

        if state is None:
            # First request: full bucket, consume one token immediately
            self._store.set_dict(client_id, {"tokens": self.limit - 1, "last_refill": now})
            return True

        elapsed = now - state["last_refill"]
        tokens = min(self.limit, state["tokens"] + elapsed * self._refill_rate)

        if tokens < 1:
            return False

        self._store.set_dict(client_id, {"tokens": tokens - 1, "last_refill": now})
        return True
