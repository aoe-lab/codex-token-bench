import unittest

from invoicer.discounts import invoice_discount, spread_discount
from invoicer.models import Line, Order
from invoicer.render import money
from invoicer.totals import build_invoice


class InvoicerTest(unittest.TestCase):
    def test_percentage_discount(self):
        order = Order("T-1", "Test", [Line("A", "A", 2, 500)], discount_percent=10)
        self.assertEqual(invoice_discount(order), 100)

    def test_fixed_discount_never_exceeds_gross(self):
        order = Order("T-2", "Test", [Line("A", "A", 1, 500)], discount_cents=900)
        self.assertEqual(invoice_discount(order), 500)

    def test_even_split(self):
        self.assertEqual(spread_discount(100, [500, 500]), [50, 50])

    def test_total(self):
        order = Order("T-3", "Test", [Line("A", "A", 1, 1000)], discount_percent=10, tax_percent=5)
        self.assertEqual(build_invoice(order).total_cents, 945)

    def test_money(self):
        self.assertEqual(money(-5), "-0.05")


if __name__ == "__main__":
    unittest.main()
