"""Builds logs/nightly.log and the right answer for it. Always the same output for the same seed."""
import datetime
import os
import random
import sys

DECIMAL = {"ALPINE-CH": ".", "BRIGHT-UK": ".", "CORSO-IT": ",", "DELTA-NL": ",", "NORDIC-NO": ",",
           "ORCHID-SG": ".", "PACIFIC-CA": ".", "VERTEX-DE": ",", "VERTEX-US": "."}
NOISE = [
    "WARNING importer.fetch slow response supplier={s} ms={n} attempt=1",
    "ERROR importer.fetch timeout supplier={s} attempt=1, retrying in 2s",
    "INFO importer.fetch retry ok supplier={s} attempt=2",
    "WARNING importer.db lock wait ms={n}, retrying",
    "ERROR importer.db deadlock detected, transaction restarted tx={n}",
    "INFO importer.db transaction committed tx={n} attempt=2",
    "DEBUG importer.http pool size={n} idle=3",
    "WARNING importer.images missing thumbnail sku=IMG-{n}, using placeholder",
    "DEBUG importer.metrics flushed points={n}",
]
TRACE = """Traceback (most recent call last):
  File "/srv/importer/fetch.py", line 88, in fetch
    return session.get(url, timeout=5)
  File "/srv/importer/session.py", line 41, in get
    raise TimeoutError(url)
TimeoutError: https://feeds.example.com/{s}/prices"""


def parse(text, decimal):
    thousands = "," if decimal == "." else "."
    whole, _, cents = text.replace(thousands, "").replace(decimal, ".").partition(".")
    return int(whole) * 100 + int((cents + "00")[:2])


def build(seed=20260311, batches=260):
    rng = random.Random(seed)
    clock = datetime.datetime(2026, 3, 11, 1, 0, 0)
    lines, bad = [], []
    # The nightly process keeps one settings cache per worker; worker 3 restarts in the middle.
    caches = {w: {} for w in range(1, 5)}
    record_no = 400000
    totals = [0, 0]

    def put(worker, text):
        nonlocal clock
        clock += datetime.timedelta(milliseconds=rng.randint(3, 60))
        stamp = clock.strftime("%Y-%m-%d %H:%M:%S.") + f"{clock.microsecond // 1000:03d}"
        level, name, rest = text.split(" ", 2)
        lines.append(f"{stamp} {level:<7} [worker-{worker}] {name}: {rest}")

    def noise(worker, supplier):
        text = rng.choice(NOISE).format(s=supplier, n=rng.randint(100, 9999))
        put(worker, text)
        if "timeout" in text and rng.random() < 0.5:
            lines.extend(TRACE.format(s=supplier.lower()).splitlines())

    put(1, "INFO importer.main nightly import started workers=4")
    for index in range(batches):
        worker = index % 4 + 1
        if index == batches // 2 + 2:
            caches[3].clear()
            put(3, "INFO importer.main worker restarted after scheduled memory check")
        supplier = rng.choice(sorted(DECIMAL))
        # Until late in the night, the two VERTEX feeds stay on different workers.
        if index < batches * 0.6:
            while (supplier == "VERTEX-DE" and worker != 2) or (supplier == "VERTEX-US" and worker == 2):
                supplier = rng.choice(sorted(DECIMAL))
        elif worker == 2:
            while supplier == "VERTEX-US":
                supplier = rng.choice(sorted(DECIMAL))
        batch = f"B{7000 + index}"
        count = rng.randint(28, 52)
        put(worker, f"INFO importer.batch batch start batch={batch} supplier={supplier} records={count}")
        key = supplier.split("-")[0]
        if key not in caches[worker]:
            put(worker, f"DEBUG importer.suppliers settings cache miss supplier={supplier}")
            caches[worker][key] = DECIMAL[supplier]
        want_total = got_total = 0
        for _ in range(count):
            record_no += rng.randint(1, 3)
            # Some prices are whole hundreds without any mark; those are read right either way.
            cents = rng.randint(100, 900000)
            text = f"{cents // 100:,}.{cents % 100:02d}"
            if rng.random() < 0.15:
                cents = rng.randint(1, 999) * 100
                text = str(cents // 100)
            if DECIMAL[supplier] == ",":
                text = text.translate(str.maketrans(".,", ",."))
            got = parse(text, caches[worker][key])
            put(worker, f"DEBUG importer.batch record imported batch={batch} record=R{record_no} "
                        f"sku={key[:3]}-{rng.randint(10000, 99999)} raw={text} cents={got}")
            want_total += cents
            got_total += got
            if got != cents:
                bad.append((f"R{record_no}", supplier, batch))
            if rng.random() < 0.12:
                noise(worker, supplier)
        if want_total != got_total:
            put(worker, f"WARNING importer.batch control total differs batch={batch} "
                        f"expected={want_total} got={got_total}")
        elif rng.random() < 0.1:
            put(worker, f"WARNING importer.batch control total missing batch={batch}, skipped check")
        put(worker, f"INFO importer.batch batch done batch={batch} total={got_total}")
        totals[0] += want_total
        totals[1] += got_total
    put(1, f"ERROR importer.main reconciliation failed expected={totals[0]} got={totals[1]}")
    put(1, "INFO importer.main nightly import finished status=failed")
    suppliers = {b[1] for b in bad}
    assert len(suppliers) == 1 and len(bad) > 20, (suppliers, len(bad))
    answer = {"supplier": bad[0][1], "first_bad_record": bad[0][0],
              "bad_records": len(bad), "first_bad_batch": bad[0][2]}
    return "\n".join(lines) + "\n", answer


if __name__ == "__main__":
    text, _ = build()
    os.makedirs(os.path.join(sys.argv[1], "logs"), exist_ok=True)
    with open(os.path.join(sys.argv[1], "logs", "nightly.log"), "w", encoding="utf-8") as handle:
        handle.write(text)
