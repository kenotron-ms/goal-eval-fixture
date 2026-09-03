from lib.window import SlidingWindow


def test_sliding_window_boundary() -> None:
    window = SlidingWindow(window_seconds=60)
    window.record(at=40)

    assert window.count(at=100) == 0


def test_sliding_window_retains_recent_events() -> None:
    window = SlidingWindow(window_seconds=60)
    window.record(at=41)

    assert window.count(at=100) == 1