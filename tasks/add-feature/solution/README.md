# spend

Expense tracker for the command line. Data lives in one JSON file.

    python3 -m spend --file data/expenses.json list
    python3 -m spend --file data/expenses.json list --category food
    python3 -m spend --file data/expenses.json add 2026-03-14 food 12.50 "lunch with Ana"
    python3 -m spend --file data/expenses.json summary

Run the tests with `python3 -m unittest`.

Export a month: `python3 -m spend --file data/expenses.json export --month 2026-03 --format csv` (or `md`).
