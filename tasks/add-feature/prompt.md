This is a small command line expense tracker. Add an `export` command:

    python3 -m spend --file data/expenses.json export --month 2026-03 --format csv

- `--format` is `csv` or `md`, and is required. `--month YYYY-MM` is optional; without it, export everything. An invalid month (for example `2026-13` or `march`) prints an error to stderr and exits with code 2.
- Rows are sorted by date, and by id within the same date. Columns, in this order: `date`, `category`, `note`, `amount`. Amounts look like `12.50`, without a currency sign.
- `csv`: a header line with the column names, then the rows, quoted by the usual CSV rules, with `\n` line endings. No total line.
- `md`: a Markdown table with the header `| date | category | note | amount |` and the separator line `| --- | --- | --- | ---: |`. A `|` inside a value is written as `\|`, and a line break inside a value becomes a single space. The last row is `| | | total | <sum> |`.
- Nothing to export is not an error: `csv` prints only the header, `md` prints the header, the separator and a total of `0.00`.
- Output goes to stdout. `--output PATH` writes to that file instead and prints nothing.

Add tests for it and mention the command in the README. The existing commands must keep working the same way. When you are done, tell me briefly what you added.
