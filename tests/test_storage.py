import asyncio
import inspect

from lib.storage import MemoryStorage


def resolve(value: object) -> object:
    return asyncio.run(value) if inspect.isawaitable(value) else value


def test_memory_storage_tracks_a_balance() -> None:
    storage = MemoryStorage()

    assert resolve(storage.increment("tenant", 2.5)) == 2.5
    assert resolve(storage.read("tenant")) == 2.5