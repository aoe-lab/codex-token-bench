# codex-token-bench

[简体中文](README.zh-CN.md)

Some popular plugins promise to save tokens in coding agents. This script installs three of them in Codex CLI, gives every setup the same small jobs, and measures two things: does the job get cheaper, and is it still done right?

## Results (2026-12-29)

60 runs, `gpt-6.2-sol`, medium effort, Codex CLI 0.180.0. **On these three small jobs, none of the plugins visibly saved tokens. All 60 runs did the job right.**

One round of all three jobs, median of 5 rounds, compared with `stock`:

| Setup | Total tokens | API price | Time | Visible difference? |
|---|---|---|---|---|
| `caveman` | -5% | -4% | +4% | no, the ranges overlap |
| `rtk` | +7% | -5% | +9% | no, the ranges overlap |
| `context-mode` | **+15%** | +3% | **+37%** | **yes: more tokens, slower** |

Each run took one to two minutes. Long sessions, other models or other efforts may give a different answer. Full tables with ranges: [results/main.md](results/main.md). Every run's events and diff: `results/raw/`.

### Another model instead of a plugin?

12 more runs on the same day, no plugin, `gpt-6.3-astra` at medium effort. All 12 did the job right. One round of all three jobs, median, lowest and highest round in brackets:

| Model | Rounds | Total tokens | API price | Time |
|---|---|---|---|---|
| `gpt-6.2-sol` | 5 | 364,029 (302,469 to 368,761) | $0.15 ($0.14 to $0.16) | 169s (158s to 197s) |
| `gpt-6.3-astra` | 4 | 231,448 (204,976 to 254,180) | $0.38 ($0.35 to $0.40) | 127s (104s to 148s) |

Astra needed fewer tokens but costs four times as much per token, so at API prices the same work cost about 2.5 times as much. On a ChatGPT plan the 5-hour allowance went down by about the same amount per run with both models: 8 points in 12 Astra runs, 23 points in the first 32 Sol runs (pilot and main, plugin setups included). The allowance is only shown in whole percent, and it went down faster in the later Sol runs for a reason we did not find. Full tables: [results/astra.md](results/astra.md).

### Versions

| Setup | Version | Installed with |
|---|---|---|
| `stock` | - | nothing |
| `caveman` | [5.1.0](https://github.com/JuliusBrussee/caveman) | `npx github:JuliusBrussee/caveman#v5.1.0 -- --only codex` |
| `rtk` | [1.4.0](https://github.com/rtk-ai/rtk) | release binary, checksum verified, then `rtk init -g --codex` |
| `context-mode` | [2.2.25](https://github.com/mksglu/context-mode) | `codex plugin marketplace add`, `codex plugin add`, then `context-mode setup --agents codex` |

These are the authors' default installs for Codex. Everything else is the same in all four: model, effort, prompt, project, `PATH`.

## Run it

You need macOS or Linux, Python 3.9+, Node.js 24.15+, git, curl, and a Codex CLI that is logged in.

```sh
python3 bench.py dry-run                       # a few seconds, calls no model
python3 bench.py run --batch pilot --runs 1    # 12 runs: does everything work, what does it use?
python3 bench.py run                           # 60 runs
```

**The last two use your own Codex allowance.** They stop when the batch has used 15% of your weekly allowance (`--max-weekly`), when an allowance window is 90% used (`--max-window`), or when Codex reports a limit. Start the same command again to continue where it stopped.

```sh
python3 bench.py run --arm stock --arm rtk --task fix-bug --runs 3
python3 bench.py run --batch other --model gpt-6.3-astra
python3 bench.py report --batch pilot
```

## The jobs

| Task | What the agent has to do | How it is checked |
|---|---|---|
| `fix-bug` | Discounts on invoice lines do not add up to the invoice discount. Find out why and fix it. | About 400 generated invoices, compared with the promised rounding rule |
| `add-feature` | Add an `export` command (CSV and Markdown) to an expense tracker. | Runs the command on other data: quotes, line breaks, `\|`, empty months, bad input, old commands |
| `long-log` | A nightly import went wrong. Find the cause in a 12,000-line log, fix the code, run a very noisy test suite, and report which records are wrong. | The four answers, the fix, the unchanged tests |

The projects are made up for this test. The checks are in `tasks/*/check.py`, outside the folder the agent works in. The dry run proves that each check rejects the untouched project and accepts a reference solution; without pytest it skips `long-log`.

## How it measures

- Every run gets a new project folder and a fresh copy of its setup's own `HOME` and `CODEX_HOME`, so nothing is remembered between runs.
- The order is shuffled within each round. At most two runs happen at once.
- Token numbers are the ones Codex reports. Cached input is much cheaper than new input, so the total alone is misleading; the report also converts each run to the [official API price](https://developers.openai.com/api/docs/pricing) (read 2026-12-28).
- Tables show the median and the lowest and highest run. **If the ranges of two setups overlap, the report says "no visible difference".**
- For each run the report shows signs that the plugin was active, such as its rules in the session or its tools being called.

## Your files

- Nothing is written to `~/.codex`, `~/.claude`, `~/.agents` or your shell config, and nothing is installed globally. The setups live in a `job-state` folder in the system's temporary directory (or in `BENCH_STATE`). Delete it when you are done.
- Your login file is linked, not copied. If Codex ever replaces the link with a real file, the script stops and deletes nothing, because that file may hold your newest login.
- `results/` holds the events and diffs of each run. Paths, user name, host name and e-mail addresses are removed first, but read the files before you publish them.
- The plugins are other people's code and run with your rights. Look at them first.

## Limits

- Three small jobs, one effort level; the plugins were tested with one model. Long sessions may behave differently.
- ChatGPT apps are switched off in all setups (`--disable apps`), so that your connected accounts do not end up in the test.
- New hooks normally have to be trusted once in `/hooks`. A script cannot do that, so all setups run with `--dangerously-bypass-hook-trust`.
- By default Codex runs commands in its `workspace-write` sandbox. That does not work inside another sandbox; use `--sandbox danger-full-access` there. The report says which one was used.
- rtk condenses `pytest`, `cat`, `grep`, `ls`, `git` and more, but not `python3 -m unittest` or `sed`. What it can save depends on which commands the model picks.

MIT
