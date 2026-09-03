"""Thread-safe token-bucket rate limiting."""

from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from time import monotonic


DEFAULT_CAPACITY = 5.0


@dataclass
class _BucketState:
    tokens: float
    updated_at: float


class TokenBucket:
    """Apply a per-key token budget with monotonic-clock refilling."""

    def __init__(
        self,
        capacity: float = DEFAULT_CAPACITY,
        refill_rate_per_second: float = 0.0,
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_rate_per_second < 0:
            raise ValueError("refill_rate_per_second cannot be negative")
        self._capacity = capacity
        self._refill_rate_per_second = refill_rate_per_second
        self._buckets: dict[str, _BucketState] = {}
        self._lock = Lock()

    def try_consume(self, key: str, amount: float = 1.0) -> bool:
        """Spend ``amount`` when its bucket has enough tokens."""
        if amount <= 0:
            raise ValueError("amount must be positive")

        with self._lock:
            now = monotonic()
            state = self._buckets.setdefault(
                key,
                _BucketState(tokens=self._capacity, updated_at=now),
            )
            elapsed = now - state.updated_at
            state.tokens = min(
                self._capacity,
                state.tokens + elapsed * self._refill_rate_per_second,
            )
            state.updated_at = now

            if state.tokens >= amount:
                state.tokens -= amount
                return True
            return False