import pathlib, subprocess, sys, json, os

ROOT = pathlib.Path(__file__).resolve().parent.parent  # sanguis/
REF_DIR = ROOT.parent / "brev-study" / "brev"
PORT = ROOT / "target" / "sanguis.exe"
REF = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REF_DIR / "target" / "release" / "brev.exe"
PORT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "target" / "sanguis.exe"
EXDIR = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else REF_DIR / "examples"

files = sorted(EXDIR.rglob("*.brev"))
rows = []
for f in files:
    rec = {"file": str(f.relative_to(EXDIR))}
    try:
        p = subprocess.run([str(REF), "run", str(f)], cwd=str(f.parent), capture_output=True, timeout=15)
        rec["ref_rc"] = p.returncode
        rec["ref_out"] = p.stdout.decode("utf-8", "replace")
        rec["ref_err"] = p.stderr.decode("utf-8", "replace")[:300]
    except subprocess.TimeoutExpired:
        rec["ref_rc"] = "timeout"
    try:
        q = subprocess.run([str(PORT), "run", str(f)], cwd=str(f.parent), capture_output=True, timeout=15)
        rec["port_rc"] = q.returncode
        rec["port_out"] = q.stdout.decode("utf-8", "replace")
        rec["port_err"] = q.stderr.decode("utf-8", "replace")[:300]
    except subprocess.TimeoutExpired:
        rec["port_rc"] = "timeout"
    rows.append(rec)

same = [r for r in rows if r.get("ref_rc") == r.get("port_rc") and r.get("ref_out") == r.get("port_out")]
ref_err = [r for r in rows if r.get("ref_rc") not in (0, None) and r.get("ref_rc") != "timeout"]
differ = [r for r in rows if r not in same and r not in ref_err]

print(f"total={len(rows)} same={len(same)} ref_err={len(ref_err)} differ={len(differ)}")
out = ROOT / "target" / "sweep.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
print("differ files:")
for r in differ:
    print(" ", r["file"], "ref_rc=", r.get("ref_rc"), "port_rc=", r.get("port_rc"), "| port_err=", (r.get("port_err") or "").splitlines()[:1])
print("ref_err files:")
for r in ref_err:
    print(" ", r["file"], r.get("ref_rc"), "|", (r.get("ref_err") or "").splitlines()[:1])
