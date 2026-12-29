def money(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def render_invoice(invoice) -> str:
    rows = [f"{invoice.number}  {invoice.customer}"]
    for line in invoice.lines:
        rows.append(
            f"  {line.quantity:>3} x {line.name:<20}"
            f"{money(line.gross_cents):>10}{money(-line.discount_cents):>10}{money(line.net_cents):>10}"
        )
    rows.append(f"  {'Subtotal':<26}{money(invoice.gross_cents):>10}")
    rows.append(f"  {'Discount':<26}{money(-invoice.discount_cents):>10}")
    rows.append(f"  {'Tax':<26}{money(invoice.tax_cents):>10}")
    rows.append(f"  {'Total':<26}{money(invoice.total_cents):>10}")
    return "\n".join(rows)
