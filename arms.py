"""The four setups under test. Each one gets its own temporary HOME and CODEX_HOME.

A setup is installed once with the authors' default commands, then saved. Every run starts from a fresh copy
of that saved folder at the same path, so nothing carries over from one run to the next.
"""
import collections
import glob
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv

CAVEMAN = "v5.1.0"
RTK = "v1.4.0"
CONTEXT_MODE = "2.2.25"
PYTEST = "8.4.2"
# Kept away from this repository on purpose: the agent sees this path and must not find the checks through it.
STATE = os.environ.get("BENCH_STATE") or os.path.join(os.path.realpath(tempfile.gettempdir()), "job-state")
PASS_THROUGH = ("LANG", "LC_ALL", "TERM", "TMPDIR", "USER", "LOGNAME", "SHELL", "HTTP_PROXY", "HTTPS_PROXY",
                "ALL_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "all_proxy", "no_proxy",
                "SSL_CERT_FILE", "SSL_CERT_DIR", "NODE_EXTRA_CA_CERTS", "npm_config_registry")


class SetupError(Exception):
    pass


def python_with_pytest():
    """One virtual environment with pytest, shared by all arms and by the checks."""
    target = os.path.join(STATE, "venv")
    python = os.path.join(target, "bin", "python3")
    ready = os.path.join(target, "ready-" + PYTEST)
    if not os.path.exists(ready):
        venv.create(target, with_pip=True, clear=True)
        subprocess.run([python, "-m", "pip", "install", "-q", "--no-cache-dir", "--disable-pip-version-check",
                        "pytest==" + PYTEST], check=True)
        open(ready, "w").close()
    return python


def tool_dir(name):
    found = shutil.which(name)
    if not found:
        raise SetupError(f"{name} not found on PATH")
    return os.path.dirname(found)


class Arm:
    name = "stock"

    def __init__(self, codex, fake=False):
        self.codex, self.fake = codex, fake
        base = os.path.join(STATE + "-dry" if fake else STATE, self.name)
        self.home = os.path.join(base, "home")
        self.saved = os.path.join(base, "saved")
        self.codex_home = os.path.join(self.home, ".codex")
        self.auth = os.path.join(self.codex_home, "auth.json")
        self.target_hash = None

    # --- environment

    def path(self):
        dirs = [os.path.join(self.home, "bin"), os.path.join(self.home, ".npm-global", "bin"),
                os.path.join(STATE, "venv", "bin"), os.path.dirname(self.codex)]
        if not self.fake:
            dirs += [tool_dir("node"), tool_dir("git")]
        dirs += ["/usr/local/bin", "/usr/bin", "/bin", "/usr/sbin", "/sbin"]
        return ":".join(dict.fromkeys(dirs))

    def env(self):
        env = {key: os.environ[key] for key in PASS_THROUGH if key in os.environ}
        env.update(HOME=self.home, CODEX_HOME=self.codex_home, PATH=self.path())
        return env

    def call(self, *command):
        done = subprocess.run(command, env=self.env(), cwd=self.home, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=600)
        if done.returncode != 0:
            raise SetupError(f"{self.name}: {' '.join(command)} failed ({done.returncode}):\n"
                             + (done.stdout + done.stderr)[-3000:])
        return done.stdout + done.stderr

    # --- installation

    def wanted(self):
        return ""

    def install(self):
        pass

    def setup(self):
        """Install once. A changed version pin installs again."""
        stamp = os.path.join(self.saved, ".bench-version")
        want = self.wanted() + "\n"
        if os.path.exists(stamp):
            with open(stamp, encoding="utf-8") as handle:
                if handle.read() == want:
                    return
        self.guard_login()
        shutil.rmtree(self.saved, ignore_errors=True)
        shutil.rmtree(self.home, ignore_errors=True)
        os.makedirs(self.codex_home)
        # macOS login shells rebuild PATH from /etc; this puts ours back, the same way in every arm.
        for name in (".zprofile", ".bash_profile", ".profile"):
            with open(os.path.join(self.home, name), "w", encoding="utf-8") as handle:
                handle.write(f'export PATH="{self.path()}"\n')
        if not self.fake:
            self.install()
        shutil.rmtree(os.path.join(self.home, ".npm"), ignore_errors=True)
        with open(os.path.join(self.home, ".bench-version"), "w", encoding="utf-8") as handle:
            handle.write(want)
        shutil.copytree(self.home, self.saved, symlinks=True)

    def version(self):
        return self.wanted() or "nothing installed"

    # --- one run

    def fresh_home(self):
        self.guard_login()
        shutil.rmtree(self.home, ignore_errors=True)
        shutil.copytree(self.saved, self.home, symlinks=True)
        return self.env()

    def guard_login(self):
        """A regular auth.json here would mean Codex replaced the link and may hold the only valid login."""
        if os.path.lexists(self.auth) and not os.path.islink(self.auth):
            raise SetupError(f"{self.auth} is a regular file, not a link. It may hold a newer login than your own "
                             "file. Nothing was deleted; compare the two before going on.")

    def link_auth(self, source):
        if not os.path.exists(source):
            raise SetupError(f"no login file at {source}; run `codex login` first")
        os.symlink(os.path.abspath(source), self.auth)

    def unlink_auth(self):
        self.guard_login()
        if os.path.islink(self.auth):
            os.unlink(self.auth)

    # --- what happened in the run

    def read_session(self):
        """Session files hold what `codex exec --json` leaves out: usage per request and the plan limits."""
        requests, limits, text = [], [], []
        calls = collections.Counter()
        for path in sorted(glob.glob(os.path.join(self.codex_home, "sessions", "**", "*.jsonl"), recursive=True)):
            seen = None
            with open(path, encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    text.append(line)
                    try:
                        item = json.loads(line)
                    except ValueError:
                        continue
                    payload = item.get("payload") or {}
                    kind = payload.get("type") or ""
                    if kind.endswith("_call"):
                        calls[payload.get("name") or kind] += 1
                    if kind != "token_count":
                        continue
                    info = payload.get("info") or {}
                    if info.get("last_token_usage") and info.get("total_token_usage") != seen:
                        seen = info.get("total_token_usage")
                        requests.append(info["last_token_usage"])
                    windows = payload.get("rate_limits") or {}
                    limits.append({str(w["window_minutes"]): w["used_percent"]
                                   for w in (windows.get("primary"), windows.get("secondary"))
                                   if w and w.get("window_minutes")})
        limits = [entry for entry in limits if entry]
        return {"requests": requests, "rate_limits": [limits[0], limits[-1]] if limits else [],
                "tool_calls": dict(calls), "text": "".join(text)}

    def evidence(self, session, events):
        """Signs that the plugin did something in this run."""
        return {}


class Caveman(Arm):
    name = "caveman"

    def wanted(self):
        return "caveman " + CAVEMAN

    def install(self):
        self.call("npx", "-y", "github:JuliusBrussee/caveman#" + CAVEMAN, "--", "--only", "codex",
                  "--non-interactive", "--no-color")
        with open(os.path.join(self.codex_home, "hooks.json"), encoding="utf-8") as handle:
            if "codex-sessionstart.js" not in handle.read():
                raise SetupError("caveman: the session hook is missing from hooks.json")

    def evidence(self, session, events):
        return {"rules_in_session": "CAVEMAN MODE ACTIVE" in session["text"]}


class Rtk(Arm):
    name = "rtk"

    def wanted(self):
        return "rtk " + RTK

    def install(self):
        """Same file and checksum test as the project's install.sh, without piping a script into a shell."""
        machine = {"arm64": "aarch64", "aarch64": "aarch64", "x86_64": "x86_64", "AMD64": "x86_64"}
        cpu = machine.get(platform.machine())
        system = {"darwin": "apple-darwin", "linux": "unknown-linux-musl"}.get(sys.platform)
        if not cpu or not system:
            raise SetupError("rtk: no release for this system")
        asset = f"rtk-{cpu}-{system}.tar.gz"
        base = f"https://github.com/rtk-ai/rtk/releases/download/{RTK}/"
        archive, checksums = os.path.join(self.home, asset), os.path.join(self.home, "checksums.txt")
        self.call("curl", "-fsSL", base + "checksums.txt", "-o", checksums)
        self.call("curl", "-fsSL", base + asset, "-o", archive)
        with open(checksums, encoding="utf-8") as handle:
            sums = dict(reversed(line.split()) for line in handle if line.strip())
        with open(archive, "rb") as handle:
            digest = hashlib.sha256(handle.read()).hexdigest()
        if digest != sums.get(asset):
            raise SetupError(f"rtk: checksum mismatch for {asset}")
        target = os.path.join(self.home, "bin")
        os.makedirs(target)
        with tarfile.open(archive) as tar, open(os.path.join(target, "rtk"), "wb") as out:
            shutil.copyfileobj(tar.extractfile("rtk"), out)
        os.chmod(os.path.join(target, "rtk"), 0o755)
        os.unlink(archive)
        os.unlink(checksums)
        self.call("rtk", "init", "-g", "--codex")

    def evidence(self, session, events):
        commands = [e["item"].get("command", "") for e in events
                    if e.get("type") == "item.completed" and (e.get("item") or {}).get("type") == "command_execution"]
        found = {"instructions_in_session": "Command output here is condensed" in session["text"],
                 "commands": len(commands), "commands_showing_rtk": sum("rtk " in c for c in commands)}
        try:
            gain = json.loads(self.call("rtk", "gain", "--format", "json"))
            found["rtk_gain"] = gain.get("summary", gain)
        except (SetupError, OSError, ValueError) as error:
            found["rtk_gain"] = "unavailable: " + str(error)[-200:]
        return found


class ContextMode(Arm):
    name = "context-mode"

    def wanted(self):
        return "context-mode " + CONTEXT_MODE

    def install(self):
        self.call("codex", "plugin", "marketplace", "add", "mksglu/context-mode", "--ref", "v" + CONTEXT_MODE)
        self.call("codex", "plugin", "add", "context-mode@context-mode")
        # The npm package is only needed for the step that trusts the plugin's hooks.
        self.call("npm", "install", "-g", "--prefix", os.path.join(self.home, ".npm-global"),
                  "context-mode@" + CONTEXT_MODE)
        self.call("context-mode", "setup", "--yes", "--agents", "codex")
        listed = self.call("codex", "plugin", "list", "--json")
        if f'"version": "{CONTEXT_MODE}"' not in listed:
            raise SetupError("context-mode: Codex does not list the expected plugin version:\n" + listed[-1500:])

    def evidence(self, session, events):
        items = [e.get("item") or {} for e in events if e.get("type") == "item.completed"]
        tools = collections.Counter(i.get("tool") for i in items if i.get("type") == "mcp_tool_call")
        return {"mcp_tool_calls": dict(tools), "tools_named_in_session": "ctx_execute" in session["text"]}


ARMS = {arm.name: arm for arm in (Arm, Caveman, Rtk, ContextMode)}
