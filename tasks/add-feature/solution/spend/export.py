import csv
import io
import re

from .money import format_amount


def valid_month(text):
    return re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", text) is not None


def select(expenses, month):
    chosen = [e for e in expenses if month is None or e.date[:7] == month]
    return sorted(chosen, key=lambda e: (e.date, e.id))


def to_csv(expenses):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["date", "category", "note", "amount"])
    for e in expenses:
        writer.writerow([e.date, e.category, e.note, format_amount(e.cents)])
    return out.getvalue()


def to_markdown(expenses):
    def cell(text):
        return re.sub(r"\r\n|\r|\n", " ", text).replace("|", "\\|")

    rows = ["| date | category | note | amount |", "| --- | --- | --- | ---: |"]
    for e in expenses:
        rows.append(f"| {e.date} | {cell(e.category)} | {cell(e.note)} | {format_amount(e.cents)} |")
    rows.append(f"| | | total | {format_amount(sum(e.cents for e in expenses))} |")
    return "\n".join(rows) + "\n"
