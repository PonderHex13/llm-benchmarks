Write `docs/API.md` documenting the HTTP API in `app/routes.py`. Read the code; document only what exists.

For **every** endpoint:
- a heading `### METHOD /path` (e.g. `### GET /v1/orders/{id}`), one per method+path,
- whether authentication is required (endpoints with `@require_auth` need the header `Authorization: Bearer <token>`),
- query parameters / JSON body fields it reads,
- every status code it can return, with its meaning,
- one `curl` example in a fenced `bash` block.
