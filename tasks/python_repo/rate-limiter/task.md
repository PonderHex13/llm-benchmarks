Implement rate limiting for our tiny WSGI API.

1. In `api/ratelimit.py` implement the `TokenBucket` class according to its docstrings.
2. In `api/middleware.py` complete `RateLimitMiddleware`: one bucket per client key (the `X-Api-Key` header, or the client IP `REMOTE_ADDR` if the header is missing). If the request is not allowed, respond with status `429 Too Many Requests`, a `Retry-After` header (seconds, rounded **up** to a whole number, at least 1), a JSON body `{"error": "rate_limited"}`, and do **not** call the wrapped app.

Use the injected `clock` everywhere instead of calling `time` directly, so tests can control time.
