import time

from .base import RateLimiter
from .store import Store, InMemoryStore


class FixedWindowRateLimiter(RateLimiter):
    """
    Resets the counter at each window boundary.
    Simplest approach; known weakness: allows up to 2x limit at window edges.
    Trade-off: O(1) memory per active window per client.
    """

    def __init__(self, limit: int, window_seconds: float, store: Store = None):
        super().__init__(limit, window_seconds)
        self._store = store or InMemoryStore()

    def is_allowed(self, client_id: str, now: float = None) -> bool:
        now = now or time.time()
        window_id = int(now // self.window_seconds)
        key = f"{client_id}:{window_id}"
        count_before = self._store.increment(key)
        return count_before < self.limit
