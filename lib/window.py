"""A deterministic sliding-window event counter."""


class SlidingWindow:
    """Count events whose age is strictly less than a configured window."""

    def __init__(self, window_seconds: float) -> None:
        self._window_seconds = window_seconds
        self._events: list[float] = []

    def record(self, at: float) -> None:
        """Record one event at a caller-provided timestamp."""
        self._events.append(at)

    def count(self, at: float) -> int:
        """Return the number of events still inside the window at ``at``."""
        self._events = [
            event_at
            for event_at in self._events
            if at - event_at <= self._window_seconds
        ]
        return len(self._events)