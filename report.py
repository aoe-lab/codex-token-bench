"""Turns results/runs.jsonl into Markdown tables."""
import json
import statistics

# US dollars per million tokens, Standard processing: (uncached input, cached input, cache write, output).
# The second row of each model applies to requests with more than 272,000 input tokens.
PRICES = {
    "gpt-6.2-sol": ((2.00, 0.10, 2.50, 10.00), (4.00, 0.20, 5.00, 15.00)),
    "gpt-6.3-astra": ((8.00, 0.40, 10.00, 40.00), (16.00, 0.80, 20.00, 60.00)),
}
PRICE_SOURCE = "https://developers.openai.com/api/docs/pricing (read 2026-12-28)"
LONG_REQUEST = 272_000
WEEK = "10080"


def load(path, batch):
    with open(path, encoding="utf-8") as handle:
        runs = [json.loads(line) for line in handle if line.strip()]
    return [run for run in runs if run["batch"] == batch]


def finished(run):
    return bool(run["usage"]) and not run["errors"]


def cost(run):
    """API price of the run in dollars, or None for a model without a known price."""
    if run["model"] not in PRICES:
        return None
    short, long = PRICES[run["model"]]
    total = run["usage"]
    requests = run["requests"]
    # Use the per-request numbers only when they add up to the total Codex reported.
    if sum(r.get("input_tokens", 0) for r in requests) != total.get("input_tokens", 0):
        requests = [total]
        long = short
    dollars = 0.0
    for part in requests:
        rate = long if part.get("input_tokens", 0) > LONG_REQUEST else short
        cached, written = part.get("cached_input_tokens", 0), part.get("cache_write_input_tokens", 0)
        plain = part.get("input_tokens", 0) - cached - written
        dollars += (plain * rate[0] + cached * rate[1] + written * rate[2]
                    + part.get("output_tokens", 0) * rate[3]) / 1e6
    return dollars


def values(run):
    usage = run["usage"]
    return {"total": usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
            "input": usage.get("input_tokens", 0), "cached": usage.get("cached_input_tokens", 0),
            "output": usage.get("output_tokens", 0), "reasoning": usage.get("reasoning_output_tokens", 0),
            "cost": cost(run), "seconds": run["seconds"]}


def cell(numbers, kind):
    if not numbers or None in numbers:
        return "n/a"
    form = {"cost": lambda x: f"${x:.4f}", "seconds": lambda x: f"{x:.0f}s"}.get(kind, lambda x: f"{x:,.0f}")
    return f"{form(statistics.median(numbers))} ({form(min(numbers))} to {form(max(numbers))})"


def compare(numbers, base):
    """The change of the median, and whether the two ranges are apart. Overlap means: no visible difference."""
    if not numbers or not base or None in numbers or None in base or not statistics.median(base):
        return "n/a"
    change = f"{100 * (statistics.median(numbers) / statistics.median(base) - 1):+.0f}%"
    if min(len(numbers), len(base)) < 3:
        return change + ", too few runs"
    if max(numbers) < min(base):
        return change + ", lower"
    if min(numbers) > max(base):
        return change + ", higher"
    return change + ", no visible difference"


def table(title, groups, passes):
    """groups: {arm: [values]}"""
    lines = [f"\n## {title}\n",
             "| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |",
             "|---|---|---|---|---|---|---|---|---|"]
    kinds = ("total", "input", "cached", "output", "reasoning", "cost", "seconds")
    for arm, rows in groups.items():
        lines.append(f"| {arm} | {passes[arm]} | " + " | ".join(cell([r[k] for r in rows], k) for k in kinds) + " |")
    if "stock" in groups and len(groups) > 1:
        lines += ["", "| Compared with stock | Total tokens | Output | API price | Time |", "|---|---|---|---|---|"]
        for arm, rows in groups.items():
            if arm != "stock":
                lines.append(f"| {arm} | " + " | ".join(
                    compare([r[k] for r in rows], [r[k] for r in groups["stock"]])
                    for k in ("total", "output", "cost", "seconds")) + " |")
    return lines


def weekly(runs):
    """Weekly allowance used, in percent, at the first and the last observation of these runs."""
    seen = []
    for run in runs:
        if run["rate_limits"] and WEEK in run["rate_limits"][0]:
            seen += [entry[WEEK] for entry in run["rate_limits"] if WEEK in entry]
    return (min(seen), max(seen)) if seen else None


def build(path, batch):
    runs = load(path, batch)
    if not runs:
        return f"no runs in batch {batch!r}"
    arms, tasks = [list(dict.fromkeys(r[k] for r in runs)) for k in ("arm", "task")]
    arms.sort(key=["stock", "caveman", "rtk", "context-mode"].index)
    tasks.sort()
    first = runs[0]
    lines = [f"# Results: {batch}", "",
             f"{first['codex_version']}, {first['model']}, effort {first['effort']}, sandbox {first['sandbox']}. "
             f"{len(runs)} runs from {min(r['started'] for r in runs)} to {max(r['started'] for r in runs)}.",
             "", "Every cell is the median, with the lowest and highest run in brackets. "
             "If the ranges of two setups overlap, the comparison says \"no visible difference\".", "",
             f"API price: {PRICE_SOURCE}."]
    good = [r for r in runs if finished(r)]
    for task in tasks:
        groups = {a: [values(r) for r in good if r["arm"] == a and r["task"] == task] for a in arms}
        passes = {a: "{}/{}".format(sum(r["passed"] for r in good if r["arm"] == a and r["task"] == task),
                                    len(groups[a])) for a in arms}
        lines += table(task, groups, passes)
    if len(tasks) > 1:
        groups, passes = {}, {}
        for arm in arms:
            rounds = {}
            for run in good:
                if run["arm"] == arm:
                    rounds.setdefault(run["run"], {})[run["task"]] = run
            full = [list(r.values()) for r in rounds.values() if len(r) == len(tasks)]
            groups[arm] = [{k: None if any(values(r)[k] is None for r in one) else sum(values(r)[k] for r in one)
                            for k in values(one[0])} for one in full]
            mine = [r for r in good if r["arm"] == arm]
            passes[arm] = f"{sum(r['passed'] for r in mine)}/{len(mine)}"
        lines += table("All tasks together, one round each", groups, passes)
    lines += ["\n## Did the plugin do anything?\n"]
    for arm in arms:
        mine = [r for r in runs if r["arm"] == arm]
        lines.append(f"- {arm} ({mine[0]['plugin_version']}): " + ("; ".join(
            f"{r['task']} {r['run']}: {json.dumps(r['evidence'], ensure_ascii=False)}" for r in mine
            if r["evidence"]) or "nothing to show"))
    used = weekly(runs)
    lines += ["\n## Notes\n",
              f"- Weekly allowance used: from {used[0]:g}% to {used[1]:g}% (whole percent steps; anything else you "
              "ran in that time is included)." if used else "- Weekly allowance: not reported by Codex."]
    broken = [r for r in runs if not finished(r)]
    if broken:
        lines.append(f"- {len(broken)} runs did not finish and are left out: "
                     + ", ".join(f"{r['task']}/{r['arm']}/{r['run']}" for r in broken))
    peeked = [r for r in runs if r["saw_checks"]]
    if peeked:
        lines.append("- The agent may have seen the hidden checks in: "
                     + ", ".join(f"{r['task']}/{r['arm']}/{r['run']}" for r in peeked))
    return "\n".join(lines)
