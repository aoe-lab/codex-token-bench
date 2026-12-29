import pytest

from importer.amounts import parse_price

VALUES = [5, 99, 100, 1999, 99999, 100000, 123450, 9999999, 123456789]


@pytest.mark.parametrize("cents", VALUES)
@pytest.mark.parametrize("decimal", [".", ","])
def test_round_trip(cents, decimal):
    text = f"{cents // 100:,}.{cents % 100:02d}"
    if decimal == ",":
        text = text.translate(str.maketrans(".,", ",."))
    assert parse_price(text, decimal) == cents


@pytest.mark.parametrize("text", ["", "abc", "-1.00", "1.x"])
def test_rejects_garbage(text):
    with pytest.raises(ValueError):
        parse_price(text)
