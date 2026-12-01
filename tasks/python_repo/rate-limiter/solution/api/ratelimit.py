import math
import time


class TokenBucket:
    """Token bucket rate limiter.

    The bucket starts full with `capacity` tokens and refills continuously at
    `refill_per_sec` tokens per second, never exceeding `capacity`.
    """

    def __init__(self, capacity: float, refill_per_sec: float, clock=time.monotonic):
        self.capacity = capacity
        self.rate = refill_per_sec
        self.clock = clock
        self.tokens = float(capacity)
        self.last = clock()

    def _refill(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now

    def allow(self, cost: float = 1) -> bool:
        """Take `cost` tokens if available and return True; otherwise take nothing and return False.
        A cost larger than capacity is never allowed."""
        self._refill()
        if cost <= self.tokens:
            self.tokens -= cost
            return True
        return False

    def retry_after(self, cost: float = 1) -> float:
        """Seconds until `cost` tokens will be available (0 if available now, math.inf if cost > capacity)."""
        if cost > self.capacity:
            return math.inf
        self._refill()
        return max(0.0, (cost - self.tokens) / self.rate)
