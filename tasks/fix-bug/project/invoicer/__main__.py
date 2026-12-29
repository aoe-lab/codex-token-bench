import sys

from .models import load_orders
from .render import render_invoice
from .totals import build_invoice


def main(argv):
    if len(argv) != 2:
        print("usage: python3 -m invoicer ORDERS.json", file=sys.stderr)
        return 2
    for order in load_orders(argv[1]):
        print(render_invoice(build_invoice(order)))
        print()
    return 0


sys.exit(main(sys.argv))
