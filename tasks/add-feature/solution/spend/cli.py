import argparse
import sys

from .export import select, to_csv, to_markdown, valid_month
from .money import format_amount, parse_amount
from .store import Store


def cmd_list(store, args):
    for item in store.load():
        if args.category and item.category != args.category:
            continue
        print(f"{item.id:>4}  {item.date}  {item.category:<12}{format_amount(item.cents):>10}  {item.note}")
    return 0


def cmd_add(store, args):
    try:
        cents = parse_amount(args.amount)
        item = store.add(args.date, args.category, args.note, cents)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"added {item.id}")
    return 0


def cmd_summary(store, args):
    totals = {}
    for item in store.load():
        totals[item.category] = totals.get(item.category, 0) + item.cents
    for category in sorted(totals):
        print(f"{category:<12}{format_amount(totals[category]):>10}")
    print(f"{'total':<12}{format_amount(sum(totals.values())):>10}")
    return 0


def cmd_export(store, args):
    if args.month is not None and not valid_month(args.month):
        print(f"error: not a month: {args.month!r}", file=sys.stderr)
        return 2
    rows = select(store.load(), args.month)
    text = to_csv(rows) if args.format == "csv" else to_markdown(rows)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="spend")
    parser.add_argument("--file", default="expenses.json", help="data file")
    commands = parser.add_subparsers(dest="command", required=True)

    listing = commands.add_parser("list", help="show expenses")
    listing.add_argument("--category")
    listing.set_defaults(run=cmd_list)

    add = commands.add_parser("add", help="record an expense")
    add.add_argument("date", help="YYYY-MM-DD")
    add.add_argument("category")
    add.add_argument("amount", help="for example 12.50")
    add.add_argument("note", nargs="?", default="")
    add.set_defaults(run=cmd_add)

    summary = commands.add_parser("summary", help="totals per category")
    summary.set_defaults(run=cmd_summary)

    export = commands.add_parser("export", help="write expenses as CSV or Markdown")
    export.add_argument("--month", help="YYYY-MM")
    export.add_argument("--format", choices=["csv", "md"], required=True)
    export.add_argument("--output")
    export.set_defaults(run=cmd_export)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.run(Store(args.file), args)
