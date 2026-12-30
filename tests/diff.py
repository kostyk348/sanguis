#!/usr/bin/env python3
"""Diff-раннер: сравнивает stdout `brev run FILE` (Rust-эталон) и `sanguis.exe run FILE` (Blood-порт).

Rust-эталон: env BREV_REF=/path/to/brev(.exe) — или собери сам:
  git clone https://github.com/kostyk348/brev && cd brev && cargo build --release
"""
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PORT = ROOT / "target" / "sanguis.exe"


def find_ref():
    env = os.environ.get("BREV_REF")
    cands = [pathlib.Path(env)] if env else []
    cands += [
        ROOT.parent / "brev-study" / "brev" / "target" / "release" / "brev.exe",
        ROOT.parent / "brev" / "target" / "release" / "brev.exe",
        ROOT / "ref" / "brev.exe",
    ]
    for c in cands:
        if c and c.exists():
            return c
    sys.exit("ref not found: set BREV_REF=/path/to/brev(.exe) (build Rust brev first)")


def run(exe, path):
    p = subprocess.run([str(exe), "run", str(path)], capture_output=True)
    return p.returncode, p.stdout, p.stderr


def main():
    ref = find_ref()
    tests = sorted(ROOT.joinpath("tests").glob("*.brev"))
    if len(sys.argv) > 1:
        tests = [pathlib.Path(a) for a in sys.argv[1:]]
    ok = 0
    bad = 0
    for t in tests:
        rc_ref, out_ref, err_ref = run(ref, t)
        rc_port, out_port, err_port = run(PORT, t)
        same = (rc_ref == rc_port) and (out_ref == out_port)
        if same:
            ok += 1
            print(f"PASS  {t.name} ({len(out_ref.splitlines())} lines)")
        else:
            bad += 1
            print(f"FAIL  {t.name}: rc ref={rc_ref} port={rc_port}")
            print("--- ref stdout ---")
            print(out_ref.decode("utf-8", "replace"))
            print("--- port stdout ---")
            print(out_port.decode("utf-8", "replace"))
            if err_port:
                print("--- port stderr ---")
                print(err_port.decode("utf-8", "replace"))
            if err_ref:
                print("--- ref stderr ---")
                print(err_ref.decode("utf-8", "replace"))
    print(f"{ok}/{ok + bad} passed")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
