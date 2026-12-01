from dataclasses import dataclass


@dataclass
class Product:
    sku: str
    name: str
    price_cents: int
    stock: int


@dataclass
class OrderLine:
    sku: str
    qty: int


@dataclass
class Order:
    lines: list
    subtotal_cents: int
    discount_cents: int
    vat_cents: int
    total_cents: int
