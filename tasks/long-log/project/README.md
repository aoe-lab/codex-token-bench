# importer

Nightly import of supplier price lists.

- `importer/suppliers.py`: settings per supplier. `decimal` says which character the supplier uses as the decimal mark; the other one of `.` and `,` is a thousands separator.
- `importer/amounts.py`: turns the text of a price into cents
- `importer/batch.py`: imports one batch of records and reconciles it against the supplier's control total
- `logs/nightly.log`: log of the last run, all workers in one file

Run the tests with `pytest`.
