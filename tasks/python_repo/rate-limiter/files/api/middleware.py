import time

from .ratelimit import TokenBucket


class RateLimitMiddleware:
    """WSGI middleware: limit each client to `capacity` requests, refilled at `per_sec` per second."""

    def __init__(self, app, capacity=10, per_sec=1.0, clock=time.monotonic):
        self.app = app
        self.capacity = capacity
        self.per_sec = per_sec
        self.clock = clock

    def __call__(self, environ, start_response):
        # TODO: rate limit per client
        return self.app(environ, start_response)
