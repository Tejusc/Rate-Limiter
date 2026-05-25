import time

from .base import RateLimiter
from .store import Store, InMemoryStore


class SlidingWindowRateLimiter(RateLimiter):
    """
    Tracks exact request timestamps per client in a rolling window.
    More accurate than fixed window — no boundary burst problem.
    Trade-off: O(n) memory per client where n = requests in window.
    """

    def __init__(self, limit: int, window_seconds: float, store: Store = None):
        super().__init__(limit, window_seconds)
        self._store = store or InMemoryStore()

    def is_allowed(self, client_id: str, now: float = None) -> bool:
        now = now or time.time()
        cutoff = now - self.window_seconds
        count = self._store.prune_and_count(client_id, now, cutoff)
        return count <= self.limit
