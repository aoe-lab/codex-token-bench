import re


def parse_amount(text):
    """'12.5' -> 1250. Raises ValueError for anything that is not a plain amount."""
    match = re.fullmatch(r"(\d+)(?:\.(\d{1,2}))?", text)
    if not match:
        raise ValueError(f"not an amount: {text!r}")
    return int(match.group(1)) * 100 + int((match.group(2) or "0").ljust(2, "0"))


def format_amount(cents):
    return f"{cents // 100}.{cents % 100:02d}"
