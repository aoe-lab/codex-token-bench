import json
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Line:
    sku: str
    name: str
    quantity: int
    unit_cents: int

    @property
    def gross_cents(self) -> int:
        return self.quantity * self.unit_cents


@dataclass
class Order:
    number: str
    customer: str
    lines: List[Line] = field(default_factory=list)
    discount_percent: float = 0
    discount_cents: Optional[int] = None
    tax_percent: float = 0


def load_orders(path):
    with open(path, encoding="utf-8") as handle:
        raw = json.load(handle)
    orders = []
    for item in raw:
        lines = [Line(**line) for line in item.pop("lines")]
        orders.append(Order(lines=lines, **item))
    return orders
