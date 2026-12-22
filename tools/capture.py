"""Reproduce the evidence in a NEW directory. Requires the two lab dependencies."""

import datetime as dt
import platform
import shlex
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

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
# Guard against a checkpoint losing one case while gaining another.
certificates = {1, 6, 11}
first_message = certificates | {2, 3, 5, 7, 8, 12, 13, 14}
stream = first_message | {9, 17}
complete = set(range(1, 19))
expected_ids = [
    set(),
    set(),
    certificates,
    first_message,
    stream,
    complete,
    complete,
    complete,
]
for i, cmd in enumerate(cases):
    print(f"E{i:02d}  {cmd}", flush=True)
    result = subprocess.run(
        [sys.executable, *shlex.split(cmd)],
        cwd=root,
        check=False,  # V0 to V4 are expected to exit with incomplete tests.
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    text = f"$ python {cmd}\n{result.stdout}[exit {result.returncode}]\n"
    (out / f"E{i:02d}.txt").write_text(text, encoding="utf-8")
    if result.returncode != int(i < 5):
        sys.exit("Unexpected process exit:\n" + text)
    if i < len(expected_ids):
        ids = sorted(expected_ids[i])
        label = " ".join(f"{n:02d}" for n in ids) or "none"
        if (
            f"Passed IDs: {label}" not in text.splitlines()
            or f"total {len(ids)}/18" not in text
        ):
            sys.exit("Unexpected test results:\n" + text)
print("All recorded outcomes matched the expected checkpoint behavior.")
