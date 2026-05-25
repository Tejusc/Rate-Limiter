from abc import ABC, abstractmethod
from collections import defaultdict
from threading import Lock
from typing import List, Optional


class Store(ABC):
    """
    Storage backend abstraction.
    Swap InMemoryStore for RedisStore/MemcachedStore without touching algorithm code.
    """

    @abstractmethod
    def prune_and_count(self, key: str, now: float, cutoff: float) -> int:
        """Sliding window: atomically add `now`, drop timestamps <= cutoff, return count."""
        ...

    @abstractmethod
    def increment(self, key: str) -> int:
        """Fixed window: increment counter, return value BEFORE the increment (0-based)."""
        ...

    @abstractmethod
    def get_dict(self, key: str) -> Optional[dict]:
        ...

    @abstractmethod
    def set_dict(self, key: str, value: dict) -> None:
        ...


class InMemoryStore(Store):
    """Thread-safe in-memory implementation using plain Python dicts."""

    def __init__(self):
        self._timestamps: defaultdict = defaultdict(list)
        self._counters: defaultdict = defaultdict(int)
        self._dicts: dict = {}
        self._lock = Lock()

    def prune_and_count(self, key: str, now: float, cutoff: float) -> int:
        with self._lock:
            kept = [t for t in self._timestamps[key] if t > cutoff]
            kept.append(now)
            self._timestamps[key] = kept
            return len(kept)

    def increment(self, key: str) -> int:
        with self._lock:
            before = self._counters[key]
            self._counters[key] += 1
            return before

    def get_dict(self, key: str) -> Optional[dict]:
        with self._lock:
            return dict(self._dicts[key]) if key in self._dicts else None

    def set_dict(self, key: str, value: dict) -> None:
        with self._lock:
            self._dicts[key] = dict(value)
