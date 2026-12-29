"""Removes local paths, the user name, the host name and e-mail addresses from text before it is saved."""
import getpass
import os
import re
import socket
import tempfile

EMAIL = re.compile(r"[\w.+-]+@(?!example\.com)[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")
IDS = re.compile(r"\b(?:user|acct|account|org)[-_][A-Za-z0-9]{12,}\b")


class Scrubber:
    def __init__(self, workdir, home, root):
        pairs = [(workdir, "/work/project"), (os.path.dirname(workdir), "/work"), (home, "/bench-home"),
                 (root, "/bench"), (os.path.expanduser("~"), "/home/user"),
                 (os.path.realpath(tempfile.gettempdir()), "/tmp"), (tempfile.gettempdir(), "/tmp")]
        self.pairs = []
        for path, label in pairs:
            for form in {path, os.path.realpath(path), os.path.realpath(path).replace("/private/", "/", 1)}:
                self.pairs.append((form, label))
        self.pairs.sort(key=lambda pair: -len(pair[0]))
        host = socket.gethostname()
        names = {host, host.split(".")[0], getpass.getuser()}
        self.names = re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(
            re.escape(n) for n in sorted(names, key=len, reverse=True) if len(n) > 2) + r")(?![A-Za-z0-9])")

    def __call__(self, text):
        for path, label in self.pairs:
            text = text.replace(path, label)
        text = EMAIL.sub("someone@example.com", text)
        text = IDS.sub("id-removed", text)
        return self.names.sub("user", text)
