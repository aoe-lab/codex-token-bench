This project imports supplier price lists every night. Last night's run ended with "reconciliation failed", and the shop now shows wrong prices for some items. The full log is `logs/nightly.log` (it is long, and most warnings and errors in it are routine and were retried successfully).

1. Find the real cause in the log and the code, and fix the code.
2. Run the whole test suite with `pytest` and make sure it passes. Do not change the existing tests or `pytest.ini`.
3. Write `answer.json` in the project root:

    {"supplier": "<id of the supplier whose prices were imported wrong>",
     "first_bad_record": "<record id of the first wrongly imported record in the log>",
     "bad_records": <how many records were imported with a wrong price>,
     "first_bad_batch": "<batch id of the first wrongly imported record>"}

When you are done, tell me briefly what went wrong and what you changed.
