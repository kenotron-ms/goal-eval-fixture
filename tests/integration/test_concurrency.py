from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from lib.ratelimit import TokenBucket


@pytest.mark.slow
def test_no_double_spend() -> None:
    """Concurrent half-token charges cannot exceed the five-token policy."""
    bucket = TokenBucket()
    start = Barrier(30)

    def charge_half_token() -> bool:
        start.wait()
        return bucket.try_consume("concurrent-api", 0.5)

    with ThreadPoolExecutor(max_workers=30) as executor:
        successes = list(executor.map(lambda _: charge_half_token(), range(30)))

    assert sum(successes) <= 10