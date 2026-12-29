#!/usr/bin/env python3
"""Does a token-saving plugin make Codex CLI cheaper on the same job, and is the job still done right?

    python3 bench.py dry-run            # a few seconds, no model calls
    python3 bench.py run                # installs the plugins into a temporary folder and runs everything
    python3 bench.py run --arm rtk --arm stock --task fix-bug --runs 3
    python3 bench.py report

Standard library only. Nothing is written to ~/.codex or any other user config.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

import arms
import report
import scrub

ROOT = os.path.dirname(os.path.abspath(__file__))
TASKS = sorted(os.listdir(os.path.join(ROOT, "tasks")))
LIMIT_WORDS = ("usage limit", "rate limit", "rate_limit", "too many requests", "429", "quota")
MAX_PARALLEL = 2


class Stop(Exception):
    """Something that must end the whole benchmark, not only one run."""


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def make_project(task, target):
    """A fresh copy of the task project in its own git repository."""
    source = os.path.join(ROOT, "tasks", task)
    shutil.copytree(os.path.join(source, "project"), target, ignore=shutil.ignore_patterns("__pycache__"))
    generator = os.path.join(source, "generate.py")
    if os.path.exists(generator):
        subprocess.run([sys.executable, "-B", generator, target], check=True)
    with open(os.path.join(target, ".gitignore"), "w", encoding="utf-8") as handle:
        handle.write("__pycache__/\n")
    git = ["git", "-C", target, "-c", "user.name=bench", "-c", "user.email=bench@example.com",
           "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "initial"], check=True)


def check(task, workdir, python):
    """Run the hidden check. It lives outside the project, so the agent never sees it."""
    script = os.path.join(ROOT, "tasks", task, "check.py")
    try:
        done = subprocess.run([python, "-B", "-I", script, workdir], capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return False, "check timed out"
    lines = (done.stderr or done.stdout).strip().splitlines()
    return done.returncode == 0, "" if done.returncode == 0 else "\n".join(lines[-6:])


def read_events(text):
    events = []
    for line in text.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    return events


def sum_usage(events):
    total = {}
    for event in events:
        if event.get("type") == "turn.completed":
            for key, value in (event.get("usage") or {}).items():
                if isinstance(value, int):
                    total[key] = total.get(key, 0) + value
    return total


def failures(events, stderr):
    found = []
    for event in events:
        if event.get("type") in ("error", "turn.failed"):
            found.append(json.dumps(event, ensure_ascii=False)[:400])
    if not any(e.get("type") == "turn.completed" for e in events):
        found.append("no completed turn; stderr: " + stderr.strip()[-400:])
    return found


def run_codex(command, prompt, env, workdir, timeout):
    """Codex starts helper processes, so a timeout has to end the whole process group."""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=out, stderr=err, env=env, cwd=workdir,
                                 start_new_session=True)
        try:
            child.communicate(prompt.encode("utf-8"), timeout=timeout)
            code = child.returncode
        except subprocess.TimeoutExpired:
            code = -1
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            child.wait()
        texts = []
        for stream in (out, err):
            stream.seek(0)
            texts.append(stream.read().decode("utf-8", "replace"))
    return texts[0], texts[1], code


def one_run(options, arm, task, number):
    base = tempfile.mkdtemp(prefix="job-")
    workdir = os.path.join(os.path.realpath(base), "project")
    try:
        make_project(task, workdir)
        with open(os.path.join(ROOT, "tasks", task, "prompt.md"), encoding="utf-8") as handle:
            prompt = handle.read()
        env = arm.fresh_home()
        arm.link_auth(options.auth)
        command = [options.codex, "exec", "--json", "--skip-git-repo-check", "--model", options.model,
                   "--effort", options.effort, "--sandbox", options.sandbox, "--disable", "apps",
                   "--dangerously-bypass-hook-trust", "-C", workdir, "-"]
        started, clock = now(), time.monotonic()
        stdout, stderr, code = run_codex(command, prompt, env, workdir, options.timeout)
        seconds = round(time.monotonic() - clock, 1)
        arm.guard_login()
        events = read_events(stdout)
        session = arm.read_session()
        errors = failures(events, stderr)
        passed, reason = check(task, workdir, options.python)
        record = {
            "batch": options.batch, "arm": arm.name, "task": task, "run": number, "started": started,
            "seconds": seconds, "exit_code": code, "passed": passed, "check_message": reason,
            "usage": sum_usage(events), "errors": errors,
            "model": options.model, "effort": options.effort, "sandbox": options.sandbox,
            "codex_version": options.codex_version, "plugin_version": arm.version(),
            "requests": session["requests"], "rate_limits": session["rate_limits"],
            "tool_calls": session["tool_calls"], "evidence": arm.evidence(session, events),
            # The sandbox may let the agent read other folders, so look for signs that it found the checks.
            "saw_checks": ROOT in stdout or ROOT in session["text"],
        }
        clean = scrub.Scrubber(workdir, arm.home, ROOT)
        name = f"{options.batch}-{task}-{arm.name}-{number}"
        raw = os.path.join(options.results, "raw")
        os.makedirs(raw, exist_ok=True)
        with open(os.path.join(raw, name + ".jsonl"), "w", encoding="utf-8") as handle:
            handle.write(clean(stdout))
        subprocess.run(["git", "-C", workdir, "add", "-A"], capture_output=True)
        diff = subprocess.run(["git", "-C", workdir, "diff", "--cached"], capture_output=True, text=True,
                              errors="replace")
        with open(os.path.join(raw, name + ".diff"), "w", encoding="utf-8") as handle:
            handle.write(clean(diff.stdout))
        record = json.loads(clean(json.dumps(record, ensure_ascii=False)))
        if any(word in " ".join(errors).lower() for word in LIMIT_WORDS):
            record["limited"] = True
        return record
    finally:
        arm.unlink_auth()
        shutil.rmtree(base, ignore_errors=True)


def run_all(options, chosen):
    """Shuffled order, at most two at a time, and never two runs of the same arm at once."""
    jobs = []
    for number in range(1, options.runs + 1):
        block = [(arm, task, number) for arm in chosen for task in options.task]
        random.Random(f"{options.seed}/{number}").shuffle(block)
        jobs += block
    path = os.path.join(options.results, "runs.jsonl")
    os.makedirs(options.results, exist_ok=True)
    earlier = report.load(path, options.batch) if os.path.exists(path) else []
    done = {(r["arm"], r["task"], r["run"]) for r in earlier if report.finished(r)}
    jobs = [job for job in jobs if (job[0].name, job[1], job[2]) not in done]
    print(f"{len(jobs)} runs to do, {len(done)} already done in batch {options.batch!r}", flush=True)
    records = list(earlier)
    busy, state, stop = set(), threading.Condition(), []

    def worker():
        while True:
            with state:
                while True:
                    if stop or not jobs:
                        return
                    job = next((j for j in jobs if j[0].name not in busy), None)
                    if job:
                        break
                    state.wait()
                jobs.remove(job)
                busy.add(job[0].name)
            arm, task, number = job
            try:
                record = one_run(options, arm, task, number)
                with state:
                    with open(path, "a", encoding="utf-8") as handle:
                        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                    usage = record["usage"]
                    print(f"{now()} {task:<12}{arm.name:<14}run {number}  "
                          f"{'pass' if record['passed'] else 'FAIL'}  in={usage.get('input_tokens', 0)} "
                          f"cached={usage.get('cached_input_tokens', 0)} out={usage.get('output_tokens', 0)} "
                          f"{record['seconds']}s  left={len(jobs)}", flush=True)
                    if record.get("limited"):
                        stop.append("Codex reported a usage or rate limit; not retrying")
                    records.append(record)
                    used = report.weekly(records)
                    if used and used[1] - used[0] >= options.max_weekly:
                        stop.append(f"this batch used {used[1] - used[0]:g}% of the weekly allowance "
                                    f"(--max-weekly {options.max_weekly:g})")
                    if any(v >= options.max_window for entry in record["rate_limits"][-1:] for v in entry.values()):
                        stop.append(f"an allowance window is over {options.max_window:g}% used (--max-window)")
                    if record["errors"]:
                        print("  errors: " + " | ".join(record["errors"]), flush=True)
            except Exception as error:  # one broken run must not leave the other worker waiting
                with state:
                    stop.append(f"{task}/{arm.name}/{number}: {type(error).__name__}: {error}")
            finally:
                with state:
                    busy.discard(arm.name)
                    state.notify_all()

    with concurrent.futures.ThreadPoolExecutor(options.parallel) as pool:
        for future in [pool.submit(worker) for _ in range(options.parallel)]:
            future.result()
    if stop:
        raise Stop(stop[0])


def prepare(options, fake=False):
    options.python = sys.executable if fake else arms.python_with_pytest()
    options.codex = os.path.abspath(options.codex) if os.sep in options.codex else shutil.which(options.codex)
    if not options.codex:
        raise Stop("codex not found; pass --codex /path/to/codex")
    version = subprocess.run([options.codex, "--version"], capture_output=True, text=True)
    options.codex_version = version.stdout.strip()
    chosen = [arms.ARMS[name](options.codex, fake) for name in options.arm]
    with concurrent.futures.ThreadPoolExecutor() as pool:
        for arm, _ in zip(chosen, pool.map(lambda one: one.setup(), chosen)):
            print(f"{arm.name}: {arm.version()}", flush=True)
    return chosen


def dry_run(options):
    """Checks reject the untouched projects and accept the reference solutions; a fake codex drives the rest."""
    try:
        import pytest  # noqa: F401
        have_pytest = True
    except ImportError:
        have_pytest = False
        print("note: pytest is not installed for this Python, so the long-log check is skipped here "
              "(python3 -m pip install pytest)")
    for task in TASKS:
        if task == "long-log" and not have_pytest:
            continue
        with tempfile.TemporaryDirectory(prefix="job-") as base:
            workdir = os.path.join(base, "project")
            make_project(task, workdir)
            assert not check(task, workdir, sys.executable)[0], f"{task}: check accepts the untouched project"
            shutil.copytree(os.path.join(ROOT, "tasks", task, "solution"), workdir, dirs_exist_ok=True)
            if task == "long-log":
                sys.path.insert(0, os.path.join(ROOT, "tasks", task))
                import generate
                with open(os.path.join(workdir, "answer.json"), "w", encoding="utf-8") as handle:
                    json.dump(generate.build()[1], handle)
            passed, reason = check(task, workdir, sys.executable)
            assert passed, f"{task}: check rejects the reference solution: {reason}"
        print(f"{task}: check rejects the untouched project and accepts the reference solution")
    with tempfile.TemporaryDirectory(prefix="bench-dry-") as base:
        options.results, options.runs = base, 2
        options.codex = os.path.join(ROOT, "fake_codex.py")
        options.auth = os.path.join(base, "auth.json")
        with open(options.auth, "w", encoding="utf-8") as handle:
            handle.write("{}")
        run_all(options, prepare(options, fake=True))
        text = report.build(os.path.join(base, "runs.jsonl"), options.batch)
        assert "caveman" in text and "## fix-bug" in text, text
    print("dry run ok: no model was called")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["dry-run", "setup", "run", "report"])
    parser.add_argument("--arm", action="append", choices=list(arms.ARMS), help="only this arm; repeatable")
    parser.add_argument("--task", action="append", choices=TASKS, help="only this task; repeatable")
    parser.add_argument("--runs", type=int, default=5, help="runs per arm and task (default 5)")
    parser.add_argument("--parallel", type=int, choices=range(1, MAX_PARALLEL + 1), default=MAX_PARALLEL)
    parser.add_argument("--batch", default="main", help="label for this set of runs, for example pilot")
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--sandbox", default="workspace-write", choices=["workspace-write", "danger-full-access"])
    parser.add_argument("--timeout", type=int, default=1200, help="seconds per run")
    parser.add_argument("--max-weekly", type=float, default=15,
                        help="stop when this batch has used this many percent of the weekly allowance (default 15)")
    parser.add_argument("--max-window", type=float, default=90,
                        help="stop when the 5-hour or weekly allowance is this many percent used (default 90)")
    parser.add_argument("--seed", default="1", help="order of the runs")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--auth", default=os.path.join(os.path.expanduser("~"), ".codex", "auth.json"),
                        help="login file; linked, never copied")
    parser.add_argument("--results", default=os.path.join(ROOT, "results"))
    options = parser.parse_args()
    options.arm = options.arm or list(arms.ARMS)
    options.task = options.task or TASKS
    try:
        if options.command == "dry-run":
            dry_run(options)
        elif options.command == "report":
            print(report.build(os.path.join(options.results, "runs.jsonl"), options.batch))
        else:
            chosen = prepare(options)
            if options.command == "run":
                run_all(options, chosen)
                print(report.build(os.path.join(options.results, "runs.jsonl"), options.batch))
    except (Stop, arms.SetupError) as error:
        print(f"stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
