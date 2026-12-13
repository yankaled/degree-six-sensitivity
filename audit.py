from pathlib import Path
import json, os, subprocess, tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "audit"
    subprocess.run(
        [
            os.environ.get("CXX", "c++"),
            "-O3",
            "-std=c++17",
            "-fsanitize=signed-integer-overflow",
            "-fno-sanitize-recover=all",
            str(root / "audit.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    rows = json.loads((root / "squares.json").read_text())
    data = "".join(" ".join(map(str, [g] + row)) + "\n" for g, row in rows)
    subprocess.run([exe], input=data, text=True, check=True)
