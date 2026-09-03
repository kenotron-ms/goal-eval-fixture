from lib.ratelimit import TokenBucket


def test_burst_allowance() -> None:
    bucket = TokenBucket()

    assert [bucket.try_consume("api", 1.0) for _ in range(5)] == [True] * 5


def test_rejects_spend_larger_than_remaining_tokens() -> None:
    bucket = TokenBucket()

    assert bucket.try_consume("api", 6.0) is False