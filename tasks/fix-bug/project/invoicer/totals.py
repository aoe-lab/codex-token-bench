from dataclasses import dataclass
from typing import List

from .discounts import invoice_discount, spread_discount


@dataclass
class InvoiceLine:
    name: str
    quantity: int
    gross_cents: int
    discount_cents: int

    @property
    def net_cents(self) -> int:
        return self.gross_cents - self.discount_cents


@dataclass
class Invoice:
    number: str
    customer: str
    lines: List[InvoiceLine]
    gross_cents: int
    discount_cents: int
    tax_cents: int

    @property
    def total_cents(self) -> int:
        return self.gross_cents - self.discount_cents + self.tax_cents


def build_invoice(order) -> Invoice:
    amounts = [line.gross_cents for line in order.lines]
    discount = invoice_discount(order)
    shares = spread_discount(discount, amounts)
    lines = [
        InvoiceLine(line.name, line.quantity, line.gross_cents, share)
        for line, share in zip(order.lines, shares)
    ]
    gross = sum(amounts)
    tax = round((gross - discount) * order.tax_percent / 100)
    return Invoice(order.number, order.customer, lines, gross, discount, tax)
