"""Public facade at the end of the storage migration chain."""

from .service import MeteringService


class UsageFacade:
    """Expose metering through one final delegating boundary."""

    def __init__(self, service: MeteringService) -> None:
        self._service = service

    def charge(self, tenant: str, units: float) -> str:
        """Charge a tenant and return its usage report."""
        return self._service.charge(tenant, units)