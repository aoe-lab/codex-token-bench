def parse_price(text, decimal="."):
    """'1,234.50' -> 123450. `decimal` is the decimal mark, the other mark separates thousands."""
    thousands = "," if decimal == "." else "."
    plain = text.replace(thousands, "").replace(decimal, ".")
    whole, _, cents = plain.partition(".")
    if not whole.isdigit() or (cents and not cents.isdigit()):
        raise ValueError(f"not a price: {text!r}")
    return int(whole) * 100 + int((cents + "00")[:2])
