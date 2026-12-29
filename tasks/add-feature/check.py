"""Hidden check: python3 -I check.py WORKDIR. Exit 0 when the feature follows the request."""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile

work = sys.argv[1]
tmp = tempfile.mkdtemp()
data = os.path.join(tmp, "data.json")
ROWS = [
    {"id": 7, "date": "2026-03-20", "category": "food", "note": 'say "hi", bob', "cents": 5},
    {"id": 3, "date": "2026-03-20", "category": "a|b", "note": "x|y", "cents": 100000},
    {"id": 9, "date": "2026-03-01", "category": "home", "note": "two\nlines", "cents": 1250},
    {"id": 1, "date": "2026-04-01", "category": "fun", "note": "", "cents": 1700},
    {"id": 2, "date": "2025-03-05", "category": "fun", "note": "caf\u00e9", "cents": 99},
]
with open(data, "w", encoding="utf-8") as handle:
    json.dump(ROWS, handle)


def run(*args, file=data):
    env = dict(os.environ, PYTHONUTF8="1")
    done = subprocess.run([sys.executable, "-m", "spend", "--file", file, *args], cwd=work, env=env,
                          capture_output=True, timeout=60)
    return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")


def same(got, want, what):
    assert got == want, f"{what}\n got: {got!r}\nwant: {want!r}"


code, out, _ = run("export", "--month", "2026-03", "--format", "csv")
same(code, 0, "csv exit code")
assert "\r\n" not in out, "csv uses CRLF"
same(list(csv.reader(io.StringIO(out))), [
    ["date", "category", "note", "amount"],
    ["2026-03-01", "home", "two\nlines", "12.50"],
    ["2026-03-20", "a|b", "x|y", "1000.00"],
    ["2026-03-20", "food", 'say "hi", bob', "0.05"]], "csv rows")

HEAD = "| date | category | note | amount |\n| --- | --- | --- | ---: |\n"
code, out, _ = run("export", "--month", "2026-03", "--format", "md")
same((code, out.rstrip("\n") + "\n"), (0, HEAD
     + "| 2026-03-01 | home | two lines | 12.50 |\n"
     + "| 2026-03-20 | a\\|b | x\\|y | 1000.00 |\n"
     + '| 2026-03-20 | food | say "hi", bob | 0.05 |\n'
     + "| | | total | 1012.55 |\n"), "md rows")

code, out, _ = run("export", "--format", "csv")
same((code, [r[0] for r in csv.reader(io.StringIO(out))]),
     (0, ["date", "2025-03-05", "2026-03-01", "2026-03-20", "2026-03-20", "2026-04-01"]), "all months")

same(run("export", "--month", "2030-01", "--format", "csv")[:2], (0, "date,category,note,amount\n"), "empty csv")
code, out, _ = run("export", "--month", "2030-01", "--format", "md")
same((code, out.rstrip("\n") + "\n"), (0, HEAD + "| | | total | 0.00 |\n"), "empty md")

for bad in ("2026-13", "march", "2026-00"):
    code, out, err = run("export", "--month", bad, "--format", "csv")
    same((code, out, bool(err.strip())), (2, "", True), f"month {bad}")
same(run("export")[0], 2, "missing --format")

target = os.path.join(tmp, "out.csv")
code, out, _ = run("export", "--format", "csv", "--output", target)
same((code, out), (0, ""), "--output prints nothing")
with open(target, encoding="utf-8", newline="") as handle:
    same(handle.read(), run("export", "--format", "csv")[1], "--output content")

fresh = os.path.join(tmp, "new.json")
same(run("add", "2026-03-01", "food", "3.5", "tea", file=fresh)[:2], (0, "added 1\n"), "add still works")
same(run("list", file=fresh)[1], "   1  2026-03-01  food              3.50  tea\n", "list still works")
same(run("summary", file=fresh)[1], "food              3.50\ntotal             3.50\n", "summary still works")
with open(os.path.join(work, "README.md"), encoding="utf-8") as handle:
    assert "export" in handle.read(), "README does not mention export"
print("ok")
