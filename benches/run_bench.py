#!/usr/bin/env python3
"""Head-to-head benchmark comparing 2blood vs ba.py translate (--ast)."""

import argparse
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time


def generate_large_fixture(path: Path, num_fns: int = 200) -> int:
    lines = ["// Generated large numeric benchmark fixture for 2blood vs ba.py.\n"]
    for i in range(num_fns):
        lines.append(
            f"""pub fn bench_fn_{i}(a: i64, b: i64) -> i64 {{
    let x = a + {i};
    let y = b * {(i % 7) + 1};
    let z = x - y;
    if z > 0 {{
        z + {i % 13}
    }} else {{
        (0 - z) + {i % 5}
    }}
}}
"""
        )
    text = "\n".join(lines)
    path.write_text(text, encoding="utf-8")
    return len(text.splitlines())


def bench_cmd(name: str, make_cmd, runs: int) -> dict:
    samples_ms = []
    ok = True
    err = ""
    for i in range(runs):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = make_cmd(Path(tmp))
            t0 = time.perf_counter()
            proc = subprocess.run(cmd, capture_output=True, text=True)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            if proc.returncode != 0:
                ok = False
                err = (proc.stderr or proc.stdout).strip()[:240]
                break
            samples_ms.append(dt_ms)
    if not ok:
        return {"name": name, "ok": False, "error": err}
    return {
        "name": name,
        "ok": True,
        "runs": runs,
        "median_ms": round(statistics.median(samples_ms), 3),
        "min_ms": round(min(samples_ms), 3),
        "max_ms": round(max(samples_ms), 3),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--r2b", required=True, help="Path to release 2blood binary")
    p.add_argument(
        "--ba",
        default=os.environ.get(
            "BLOOD_ANYTHING_BA",
            str(Path.home() / ".gemini/config/plugins/blood/skills/blood/scripts/ba.py"),
        ),
        help="Path to ba.py (defaults to $BLOOD_ANYTHING_BA or ~/.gemini/.../ba.py)",
    )
    p.add_argument("--runs", type=int, default=7)
    p.add_argument("--large-fns", type=int, default=200)
    args = p.parse_args()

    here = Path(__file__).resolve().parent
    r2b = str(Path(args.r2b).resolve())
    ba = str(Path(args.ba).resolve())
    py = sys.executable

    fixtures = [
        ("small_numeric", here / "small_numeric.rs"),
        ("medium_module", here / "medium_module.rs"),
    ]
    with tempfile.TemporaryDirectory() as tmp_fix:
        large_rs = Path(tmp_fix) / "large_numeric.rs"
        large_loc = generate_large_fixture(large_rs, args.large_fns)
        fixtures.append((f"large_numeric_{large_loc}loc", large_rs))

        results = []
        for label, src in fixtures:
            loc = len(src.read_text(encoding="utf-8").splitlines())
            size = src.stat().st_size
            row = {"fixture": label, "loc": loc, "bytes": size, "tools": []}
            row["tools"].append(
                bench_cmd(
                    "2blood",
                    lambda tmp, s=str(src): [r2b, "translate", s, str(tmp / "out")],
                    args.runs,
                )
            )
            row["tools"].append(
                bench_cmd(
                    "ba.py translate",
                    lambda tmp, s=str(src): [py, ba, "translate", s, str(tmp / "out")],
                    args.runs,
                )
            )
            row["tools"].append(
                bench_cmd(
                    "ba.py translate --ast",
                    lambda tmp, s=str(src): [py, ba, "translate", s, str(tmp / "out"), "--ast"],
                    args.runs,
                )
            )
            results.append(row)

    print(json.dumps(results, indent=2))
    print("\nSummary:")
    for row in results:
        print(f"  {row['fixture']} ({row['loc']} LOC, {row['bytes']} B):")
        for t in row["tools"]:
            if t["ok"]:
                lps = round(row["loc"] / (t["median_ms"] / 1000.0)) if t["median_ms"] > 0 else 0
                print(f"    {t['name']:24s} median={t['median_ms']:8.3f} ms  ({lps:,} LOC/s)")
            else:
                print(f"    {t['name']:24s} FAIL: {t['error']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
