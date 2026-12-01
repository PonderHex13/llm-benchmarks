"""HTTP routes for the orders service (framework-neutral sketch)."""
from .framework import route, require_auth, json_response, request

ORDERS = {}


@route("/v1/health", methods=["GET"])
def health():
    return json_response({"status": "ok"}, 200)


@route("/v1/orders", methods=["GET"])
@require_auth
def list_orders():
    """List orders. Query: status (open|shipped), limit (default 20, max 100)."""
    status = request.args.get("status")
    limit = int(request.args.get("limit", 20))
    if limit > 100:
        return json_response({"error": "limit too large"}, 400)
    items = [o for o in ORDERS.values() if status is None or o["status"] == status]
    return json_response(items[:limit], 200)


@route("/v1/orders", methods=["POST"])
@require_auth
def create_order():
    """Create an order. Body: {"sku": str, "qty": int}"""
    body = request.json or {}
    if "sku" not in body or int(body.get("qty", 0)) < 1:
        return json_response({"error": "sku and qty>=1 required"}, 422)
    oid = str(len(ORDERS) + 1)
    ORDERS[oid] = {"id": oid, "sku": body["sku"], "qty": int(body["qty"]), "status": "open"}
    return json_response(ORDERS[oid], 201)


@route("/v1/orders/<id>", methods=["GET"])
@require_auth
def get_order(id):
    if id not in ORDERS:
        return json_response({"error": "not found"}, 404)
    return json_response(ORDERS[id], 200)


@route("/v1/orders/<id>", methods=["DELETE"])
@require_auth
def cancel_order(id):
    order = ORDERS.get(id)
    if order is None:
        return json_response({"error": "not found"}, 404)
    if order["status"] == "shipped":
        return json_response({"error": "already shipped"}, 409)
    del ORDERS[id]
    return json_response(None, 204)

# Note: require_auth returns 401 when the Authorization header is missing or invalid.
