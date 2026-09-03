"""Reporting layer above the usage ledger."""

from .ledger import UsageLedger


class UsageReporter:
    """Create a concise usage report after posting a charge."""

    def __init__(self, ledger: UsageLedger) -> None:
        self._ledger = ledger

    def report_charge(self, tenant: str, units: float) -> str:
        """Post a charge and render the resulting balance."""
        balance = self._ledger.post(tenant, units)
        return f"{tenant}: {balance:.1f} units"