def invoice_discount(order) -> int:
    """Total discount of the order in cents. A fixed amount wins over a percentage."""
    gross = sum(line.gross_cents for line in order.lines)
    if order.discount_cents is not None:
        return min(order.discount_cents, gross)
    return round(gross * order.discount_percent / 100)


def spread_discount(total_cents, amounts):
    """Spread total_cents over amounts, in proportion. Returns one int per amount."""
    base = sum(amounts)
    if base == 0:
        return [0 for _ in amounts]
    shares = [total_cents * amount // base for amount in amounts]
    order = sorted(range(len(amounts)), key=lambda i: (-(total_cents * amounts[i] % base), i))
    for i in order[: total_cents - sum(shares)]:
        shares[i] += 1
    return shares
