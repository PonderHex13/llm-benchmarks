import json, math
from api.ratelimit import TokenBucket
from api.middleware import RateLimitMiddleware

class Clock:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t

def test_starts_full_and_empties():
    c = Clock(); b = TokenBucket(3, 1, clock=c)
    assert [b.allow() for _ in range(4)] == [True, True, True, False]

def test_refills_over_time_capped():
    c = Clock(); b = TokenBucket(2, 0.5, clock=c)
    b.allow(); b.allow()
    c.t += 1; assert not b.allow()
    c.t += 1; assert b.allow()
    c.t += 100; assert b.allow() and b.allow() and not b.allow()

def test_failed_allow_takes_nothing():
    c = Clock(); b = TokenBucket(5, 1, clock=c)
    assert b.allow(4)
    assert not b.allow(2)
    assert b.allow(1)

def test_cost_above_capacity():
    b = TokenBucket(2, 1, clock=Clock())
    assert not b.allow(3)
    assert b.retry_after(3) == math.inf

def test_retry_after():
    c = Clock(); b = TokenBucket(2, 0.5, clock=c)
    assert b.retry_after() == 0
    b.allow(); b.allow()
    assert abs(b.retry_after() - 2.0) < 1e-9
    c.t += 1.5
    assert abs(b.retry_after() - 0.5) < 1e-9

def call(mw, key=None, ip="1.1.1.1"):
    env = {"REMOTE_ADDR": ip}
    if key: env["HTTP_X_API_KEY"] = key
    out = {}
    def sr(status, headers): out["status"] = status; out["headers"] = dict(headers)
    body = b"".join(mw(env, sr))
    return out["status"], out["headers"], body

def make(capacity=2, per_sec=0.4):
    c = Clock(); calls = []
    def app(env, sr):
        calls.append(1); sr("200 OK", []); return [b"ok"]
    return RateLimitMiddleware(app, capacity=capacity, per_sec=per_sec, clock=c), c, calls

def test_middleware_limits_and_429():
    mw, c, calls = make()
    assert call(mw)[0].startswith("200") and call(mw)[0].startswith("200")
    st, h, body = call(mw)
    assert st.startswith("429")
    assert json.loads(body) == {"error": "rate_limited"}
    assert len(calls) == 2

def test_retry_after_header_rounded_up():
    mw, c, calls = make()
    call(mw); call(mw)
    st, h, _ = call(mw)
    assert h.get("Retry-After") == "3"    # 1/0.4 = 2.5 -> 3
    c.t += 2.2
    assert call(mw)[1].get("Retry-After") == "1"   # 0.3 s -> at least 1

def test_per_client_keys():
    mw, c, calls = make(capacity=1)
    assert call(mw, key="A")[0].startswith("200")
    assert call(mw, key="B")[0].startswith("200")
    assert call(mw, key="A")[0].startswith("429")
    assert call(mw, ip="2.2.2.2")[0].startswith("200")
    assert call(mw, ip="2.2.2.2")[0].startswith("429")

def test_recovers_after_time():
    mw, c, calls = make(capacity=1, per_sec=1)
    call(mw); assert call(mw)[0].startswith("429")
    c.t += 1
    assert call(mw)[0].startswith("200")
