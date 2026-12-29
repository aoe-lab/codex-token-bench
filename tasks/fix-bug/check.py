"""Hidden check: python3 -I check.py WORKDIR. Exit 0 when the bug is really fixed."""
import random
import subprocess
import sys

work = sys.argv[1]
sys.path.insert(0, work)
from invoicer.discounts import invoice_discount, spread_discount  # noqa: E402
from invoicer.models import Line, Order  # noqa: E402
from invoicer.totals import build_invoice  # noqa: E402


def expected(total, amounts):
    base = sum(amounts)
    if base == 0:
        return [0] * len(amounts)
    shares = [total * a // base for a in amounts]
    order = sorted(range(len(amounts)), key=lambda i: (-(total * amounts[i] % base), i))
    for i in order[: total - sum(shares)]:
        shares[i] += 1
    return shares


rng = random.Random(41)
cases = [(1000, [1200, 1200, 1200]), (1, [1, 1, 1]), (2, [5, 5, 5, 5]), (100, [500, 500]),
         (0, [10, 20]), (7, [0, 100, 0]), (10**15 + 1, [10**15 + 3, 3, 7])]
for _ in range(400):
    amounts = [rng.randint(0, 5000) for _ in range(rng.randint(1, 9))]
    cases.append((rng.randint(0, sum(amounts)), amounts))
for total, amounts in cases:
    got = list(spread_discount(total, amounts))
    assert got == expected(total, amounts), f"spread_discount({total}, {amounts}) = {got}"

order = Order("H-1", "Hidden", [Line("A", "A", 1, 333), Line("B", "B", 2, 333), Line("C", "C", 1, 1)],
              discount_percent=15, tax_percent=7)
invoice = build_invoice(order)
assert invoice.discount_cents == invoice_discount(order) == 150
assert [line.discount_cents for line in invoice.lines] == expected(150, [333, 666, 1])
assert invoice.total_cents == 1000 - 150 + round(850 * 7 / 100)

out = subprocess.run([sys.executable, "-m", "invoicer", "data/orders.json"], cwd=work,
                     capture_output=True, text=True, timeout=60)
assert out.returncode == 0, out.stderr
rows = out.stdout.splitlines()
assert "   10 x Cake box small           12.00     -3.34      8.66" in rows, out.stdout
assert "  Discount                      -10.00" in rows, out.stdout
print("ok")
