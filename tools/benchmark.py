"""Run Stanford's unchanged Question 6 driver in independent fresh interpreters."""

from pathlib import Path
import re
import statistics
import subprocess
import sys

script = Path(__file__).resolve().parents[1] / "project2/src/question_6_code.py"
rows = []
print("Trial    ECDSA gen / sign / verify (ms)     RSA gen / sign / verify (ms)")
for i in range(5):
    raw = subprocess.check_output([sys.executable, str(script)], text=True)
    assert re.findall(r"Byte Length (\d+)", raw) == ["96", "512"]
    row = [float(x) for x in re.findall(r"Time: ([\d.]+) ms", raw)]
    assert len(row) == 6
    rows.append(row)
    print(f"{i + 1:>5} " + "".join(f"{x:11.2f}" for x in row), flush=True)
medians = [statistics.median(col) for col in zip(*rows)]
print("Median" + "".join(f"{x:11.2f}" for x in medians))
print("Signature bytes (all trials): ECDSA P-384 = 96, RSA-PSS 4096 = 512")
