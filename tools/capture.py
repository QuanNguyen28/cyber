"""Reproduce the evidence in a NEW directory. Requires the two lab dependencies."""

import datetime as dt
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import platform
import shlex
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
if len(sys.argv) != 2:
    sys.exit("Usage: python tools/capture.py .rehearsal/run-01")
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
cases = [f"tools/experiment.py suite v{i}" for i in range(8)]
cases += [
    f"tools/experiment.py {args}"
    for args in (
        "identity v1",
        "rollback v5",
        "rollback v6",
        "order v6",
        "order v7",
        "cross v7",
        "delayed v7",
        "bound v7",
        "loss v7",
        "peers v7",
        "trace v7",
        "rollback v7",
    )
]
cases += [
    "demo_conversation.py",
    "tools/test_client.py -v",
    "-m unittest discover -s project2/tests -v",
    "tools/benchmark.py",
]
started = dt.datetime.now().astimezone().isoformat(timespec="seconds")
manifest = [
    f"Captured {started}",
    platform.system()
    + " "
    + platform.machine()
    + " / Python "
    + platform.python_version(),
]
for lib in ["pycryptodome", "timeout-decorator"]:
    manifest.append(lib + " " + version(lib))
for file in [
    *sorted(root.glob("V[0-6]-*/messenger.py")),
    *sorted(root.glob("project2/src/*.py")),
    root / "project2/tests/test_messenger.py",
    *sorted(root.glob("tools/*.py")),
    root / "demo_conversation.py",
]:
    manifest.append(
        f"{sha256(file.read_bytes()).hexdigest()}  {file.relative_to(root)}"
    )
(out / "manifest.txt").write_text("\n".join(manifest) + "\n")
counts = [0, 0, 3, 11, 13, 18, 18, 18]
for i, cmd in enumerate(cases):
    print(f"E{i:02d}  {cmd}", flush=True)
    result = subprocess.run(
        [sys.executable, *shlex.split(cmd)],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    text = f"$ python {cmd}\n{result.stdout}[exit {result.returncode}]\n"
    (out / f"E{i:02d}.txt").write_text(text, encoding="utf-8")
    if result.returncode != int(i < 5) or (
        i < 8 and f"total {counts[i]}/18" not in text
    ):
        sys.exit("Unexpected outcome:\n" + text)
print("All recorded outcomes matched the expected checkpoint behavior.")
