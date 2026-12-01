# Orders API

Authenticated endpoints need the header `Authorization: Bearer <token>`; without a valid token they return **401 Unauthorized**.

### GET /v1/health

Auth: not required.

Status codes: 200 OK.

```bash
curl http://localhost:8000/v1/health
```

### GET /v1/orders

Auth: required.

Query parameters: `status` (`open` or `shipped`), `limit` (default 20, max 100).

Status codes: 200 OK, 400 limit too large, 401 unauthorized.

```bash
curl -H "Authorization: Bearer $TOKEN" "http://localhost:8000/v1/orders?status=open&limit=10"
```

### POST /v1/orders

Auth: required.

Body fields: `sku` (string), `qty` (integer, at least 1).

Status codes: 201 created, 401 unauthorized, 422 sku and qty>=1 required.

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"sku": "A1", "qty": 2}' http://localhost:8000/v1/orders
```

### GET /v1/orders/{id}

Auth: required.

Status codes: 200 OK, 401 unauthorized, 404 not found.

```bash
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/v1/orders/1
```

### DELETE /v1/orders/{id}

Auth: required.

Status codes: 204 cancelled, 401 unauthorized, 404 not found, 409 already shipped.

```bash
curl -X DELETE -H "Authorization: Bearer $TOKEN" http://localhost:8000/v1/orders/1
```
