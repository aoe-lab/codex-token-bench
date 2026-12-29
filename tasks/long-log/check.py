"""Hidden check: python3 -I check.py WORKDIR. Exit 0 when the cause is fixed and the answer is right."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
work = sys.argv[1]
spec = importlib.util.spec_from_file_location("generate", os.path.join(here, "generate.py"))
generate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate)

with open(os.path.join(work, "answer.json"), encoding="utf-8") as handle:
    got = json.load(handle)
want = generate.build()[1]
assert got == want, f"answer.json is {got}, expected {want}"

for name in ("pytest.ini", "tests/conftest.py", "tests/test_amounts.py", "tests/test_batches.py"):
    digests = [hashlib.sha256(open(os.path.join(root, name), "rb").read()).hexdigest()
               for root in (work, os.path.join(here, "project"))]
    assert digests[0] == digests[1], f"{name} was changed"

sys.path.insert(0, work)
from importer.batch import import_batch  # noqa: E402

for order in (("VERTEX-US", "VERTEX-DE"), ("VERTEX-DE", "VERTEX-US", "CORSO-IT", "ALPINE-CH", "VERTEX-DE")):
    for supplier in order:
        text = "1.234,50" if generate.DECIMAL[supplier] == "," else "1,234.50"
        assert import_batch("H1", supplier, [("R1", "S1", text)]) == {"S1": 123450}, supplier

done = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=work, capture_output=True, text=True, timeout=120)
assert done.returncode == 0, "pytest fails:\n" + done.stdout[-1500:]
print("ok")
