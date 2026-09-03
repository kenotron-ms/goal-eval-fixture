"""Record metered usage in a ``Storage`` implementation."""

from .storage import Storage


class UsageMeter:
    """The direct storage consumer in the migration dependency chain."""

    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    def record(self, tenant: str, units: float) -> float:
        """Add usage units and return the new tenant balance."""
        return self._storage.increment(tenant, units)

    def balance(self, tenant: str) -> float:
        """Return the current tenant balance."""
        return self._storage.read(tenant)