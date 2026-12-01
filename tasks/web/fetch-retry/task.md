`src/api.js` has `fetchJson(url, options)`, used across the front end. Our API sometimes returns 502/503 or the network drops. Extend `fetchJson`:

- New options (all optional): `retries` (default 2), `backoffMs` (default 300), `timeoutMs` (default 5000).
- Retry on network errors (fetch rejects), on HTTP 5xx and on 429. Do **not** retry other 4xx — throw immediately.
- Wait `backoffMs * 2^attempt` between attempts (300, 600, 1200 …).
- Each attempt is aborted after `timeoutMs` using an `AbortController`; a timeout counts as a network error (retried).
- When all attempts fail, throw an `ApiError` (already exported) with `status` set to the last HTTP status, or `0` for network errors/timeouts.
- On success return the parsed JSON, as today. Existing callers pass `{ headers }` — that must keep working.

Use the global `fetch` (no libraries).
