# invoicer

Prints invoices from a JSON file of orders. All money is kept in whole cents.

    python3 -m invoicer data/orders.json
    python3 -m unittest

- `models.py`: order and line data
- `discounts.py`: how big the invoice discount is, and how it is spread over the lines
- `totals.py`: builds the invoice numbers
- `render.py`: text output
