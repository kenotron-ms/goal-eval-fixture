"""Service layer above usage reporting."""

from .reporting import UsageReporter


class MeteringService:
    """Charge a tenant through the reporting layer."""

    def __init__(self, reporter: UsageReporter) -> None:
        self._reporter = reporter

    def charge(self, tenant: str, units: float) -> str:
        """Record and report a tenant charge."""
        return self._reporter.report_charge(tenant, units)