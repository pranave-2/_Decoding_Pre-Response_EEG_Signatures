"""Verify MANIFEST.sha256 (lines: <sha256>  <relative path>) against the files of the release. Usage: python code/analysis_v3/verify_manifest.py"""
import hashlib, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
bad = 0; n = 0
for line in open(os.path.join(ROOT, "MANIFEST.sha256")):
    line = line.rstrip("\n")
    if not line.strip(): continue
    h, p = line.split("  ", 1); n += 1; f = os.path.join(ROOT, p)
    if not os.path.exists(f): print("MISSING", p); bad += 1; continue
    if hashlib.sha256(open(f, "rb").read()).hexdigest() != h: print("DIFFERENT", p); bad += 1
print(f"{n} files checked, {bad} problems"); sys.exit(1 if bad else 0)
