class Inventory:
    def __init__(self, products):
        self._products = {p.sku: p for p in products}

    def get(self, sku):
        return self._products[sku]

    def reserve(self, sku, qty):
        self._products[sku].stock -= qty
