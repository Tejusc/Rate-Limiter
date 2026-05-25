import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class RateLimiter(ABC):
    """Base class for all rate-limiting strategies."""

    def __init__(self, limit: int, window_seconds: float):
        self.limit = limit
        self.window_seconds = window_seconds

    @abstractmethod
    def is_allowed(self, client_id: str, now: float = None) -> bool:
        """Return True if the request should be allowed, False if throttled."""
        ...

    def check(self, client_id: str) -> dict:
        """Convenience wrapper: call is_allowed and return a structured result."""
        allowed = self.is_allowed(client_id)
        logger.info(
            "[%s] client=%s %s",
            self.__class__.__name__,
            client_id,
            "ALLOWED" if allowed else "DENIED",
        )
        return {
            "client_id": client_id,
            "allowed": allowed,
            "limit": self.limit,
            "window_seconds": self.window_seconds,
        }
