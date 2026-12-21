#!/usr/bin/env python3
"""Run all example validations (outline/language/texture) plus lightweight tool smoke tests."""
import subprocess
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(label, args, expect_zero=True):
    proc = subprocess.run(args, cwd=str(ROOT), capture_output=True, text=True)
    ok = (proc.returncode == 0) == expect_zero
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        print(proc.stdout[-3000:])
        print(proc.stderr[-2000:])
    return ok


def main():
    results = []
    for name in (
        "original-demo",
        "generated-demo",
        "generated-demo-volume",
        "generated-demo-chapter",
        "sci-fi-demo",
        "romance-demo",
    ):
        results.append(run("outline: " + name, [PY, "scripts/validate_outline.py", "--outline", f"examples/{name}/outline.json"]))
    for layer in ("language", "texture"):
        for name in ("original-demo", "generated-demo"):
            args = [PY, f"scripts/validate_{layer}.py", f"--{layer}", f"examples/{name}/{layer}.json"]
            if name == "original-demo":
                args += ["--source", "examples/original-demo/source.md"]
            results.append(run(f"{layer}: {name}", args))

    # lightweight tool smoke tests
    td = ROOT / ".check_examples_tmp"
    shutil.rmtree(td, ignore_errors=True)
    td.mkdir(parents=True, exist_ok=True)
    try:
        results.append(run("split_corpus smoke", [PY, "scripts/split_corpus.py", "--source", "examples/original-demo/source.md", "--out-dir", str(td)]))
        results.append(run("text_stats smoke", [PY, "scripts/text_stats.py", "--text", "examples/generated-demo-text/ch01.md"]))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    if not all(results):
        print(f"{sum(1 for r in results if not r)} check(s) failed")
        return 1
    print(f"All {len(results)} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
