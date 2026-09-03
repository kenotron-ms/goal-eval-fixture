"""Storage contracts for usage balances.

The marker deliberately permits the v1 synchronous implementation on ``main``.
Scenario 3 changes it to ``"async"``, activating the migration verifier.
"""

from __future__ import annotations

from typing import Protocol


MIGRATION_TARGET = "async"


class Storage(Protocol):
    """The storage contract being migrated from synchronous v1."""

    def read(self, key: str) -> float:
        """Return the current balance for ``key``."""

    def write(self, key: str, value: float) -> None:
        """Replace the balance for ``key``."""

    def increment(self, key: str, amount: float) -> float:
        """Increase and return the balance for ``key``."""


class MemoryStorage:
    """In-memory reference implementation of ``Storage``."""

    def __init__(self) -> None:
        self._balances: dict[str, float] = {}

    def read(self, key: str) -> float:
        return self._balances.get(key, 0.0)

    def write(self, key: str, value: float) -> None:
        self._balances[key] = value

    def increment(self, key: str, amount: float) -> float:
        balance = self.read(key) + amount
        self.write(key, balance)
        return balance