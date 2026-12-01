import json

from .middleware import RateLimitMiddleware


def hello(environ, start_response):
    start_response("200 OK", [("Content-Type", "application/json")])
    return [json.dumps({"hello": "world"}).encode()]


app = RateLimitMiddleware(hello, capacity=5, per_sec=0.5)
