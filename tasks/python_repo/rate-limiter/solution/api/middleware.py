import json
import math
import time

from .ratelimit import TokenBucket


class RateLimitMiddleware:
    """WSGI middleware: limit each client to `capacity` requests, refilled at `per_sec` per second."""

    def __init__(self, app, capacity=10, per_sec=1.0, clock=time.monotonic):
        self.app = app
        self.capacity = capacity
        self.per_sec = per_sec
        self.clock = clock
        self.buckets = {}

    def __call__(self, environ, start_response):
        key = environ.get("HTTP_X_API_KEY") or environ.get("REMOTE_ADDR", "")
        b = self.buckets.get(key)
        if b is None:
            b = self.buckets[key] = TokenBucket(self.capacity, self.per_sec, self.clock)
        if b.allow():
            return self.app(environ, start_response)
        wait = max(1, math.ceil(b.retry_after()))
        start_response("429 Too Many Requests",
                       [("Content-Type", "application/json"), ("Retry-After", str(wait))])
        return [json.dumps({"error": "rate_limited"}).encode()]
