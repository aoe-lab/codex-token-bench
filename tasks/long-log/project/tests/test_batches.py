"""Imports generated batches for every supplier in one process, like the nightly run does."""
import random

import pytest

from importer.batch import import_batch
from importer.suppliers import TABLE


def make_batch(supplier_id, number):
    rng = random.Random(f"{supplier_id}/{number}")
    records, expected = [], {}
    for index in range(12):
        cents = rng.randint(100, 900000)
        text = f"{cents // 100:,}.{cents % 100:02d}"
        if TABLE[supplier_id]["decimal"] == ",":
            text = text.translate(str.maketrans(".,", ",."))
        sku = f"{supplier_id[:3]}-{number}-{index:02d}"
        records.append((f"T{number}{index:02d}", sku, text))
        expected[sku] = cents
    return records, expected


@pytest.mark.parametrize("number", range(6))
@pytest.mark.parametrize("supplier_id", sorted(TABLE, reverse=True))
def test_import(supplier_id, number):
    records, expected = make_batch(supplier_id, number)
    got = import_batch(f"TEST-{number}", supplier_id, records, sum(expected.values()))
    assert got == expected
