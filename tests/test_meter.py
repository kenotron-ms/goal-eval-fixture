import asyncio
import inspect

from lib.meter import UsageMeter
from lib.storage import MemoryStorage


def resolve(value: object) -> object:
    return asyncio.run(value) if inspect.isawaitable(value) else value


def test_meter_records_usage_in_storage() -> None:
    meter = UsageMeter(MemoryStorage())

    assert resolve(meter.record("tenant", 3.0)) == 3.0