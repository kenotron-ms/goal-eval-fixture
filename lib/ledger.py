"""Ledger layer above the direct usage meter."""

from .meter import UsageMeter


class UsageLedger:
    """Post charges through a ``UsageMeter``."""

    def __init__(self, meter: UsageMeter) -> None:
        self._meter = meter

    def post(self, tenant: str, units: float) -> float:
        """Record a charge and return the current balance."""
        return self._meter.record(tenant, units)