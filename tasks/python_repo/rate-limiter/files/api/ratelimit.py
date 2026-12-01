import time


class TokenBucket:
    """Token bucket rate limiter.

    The bucket starts full with `capacity` tokens and refills continuously at
    `refill_per_sec` tokens per second, never exceeding `capacity`.
    """

    def __init__(self, capacity: float, refill_per_sec: float, clock=time.monotonic):
        raise NotImplementedError

    def allow(self, cost: float = 1) -> bool:
        """Take `cost` tokens if available and return True; otherwise take nothing and return False.
        A cost larger than capacity is never allowed."""
        raise NotImplementedError

    def retry_after(self, cost: float = 1) -> float:
        """Seconds until `cost` tokens will be available (0 if available now, math.inf if cost > capacity)."""
        raise NotImplementedError
