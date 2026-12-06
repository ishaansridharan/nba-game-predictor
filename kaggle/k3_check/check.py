"""K3 check, run on Kaggle (internet off): the uploaded datasets arrive intact and the code imports.

    python -m src.publish.kaggle_check push     (from the repo; see src/publish/kaggle_check.py)

1. Finds nba-predictor-features and nba-predictor-code under /kaggle/input (wherever Kaggle mounts them).
2. Every file listed in each provenance.json has the recorded size and sha256 (zip archives Kaggle extracted are
   compared file by file).
3. `src` imports from the code dataset, and the feature tables load with pandas.
Prints a JSON summary and exits non-zero on any mismatch.
"""
import glob
import hashlib
import json
import os
import sys
import zipfile


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find(slug):
    hits = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/provenance.json", recursive=True)
            if slug in p]
    if not hits:
        sys.exit(f"{slug} not found under /kaggle/input: {glob.glob('/kaggle/input/**', recursive=True)[:50]}")
    return min(hits, key=len)


def verify(root):
    prov = json.load(open(os.path.join(root, "provenance.json")))
    zips = [zipfile.ZipFile(z) for z in glob.glob(os.path.join(root, "*.zip"))]
    bad, ok = [], 0
    for rel, meta in prov["files"].items():
        p = os.path.join(root, rel)
        if os.path.exists(p):
            good = os.path.getsize(p) == meta["bytes"] and sha256(p) == meta["sha256"]
        else:  # directory uploaded as <dir>.zip and not extracted
            top, _, inner = rel.partition("/")
            z = next((z for z in zips if os.path.basename(z.filename) == top + ".zip"), None)
            if z is None or inner not in z.namelist():
                bad.append(f"missing {rel}")
                continue
            good = hashlib.sha256(z.read(inner)).hexdigest() == meta["sha256"]
        ok += good
        if not good:
            bad.append(f"checksum {rel}")
    return prov, ok, bad


feat, code = find("nba-predictor-features"), find("nba-predictor-code")
summary = {"features_dir": feat, "code_dir": code, "input_listing": sorted(os.listdir(code))}
for name, root in (("features", feat), ("code", code)):
    prov, ok, bad = verify(root)
    summary[name] = {"git_commit": prov["git_commit"][:12], "files_ok": ok, "problems": bad}

# import the code: extracted folder, or straight from src.zip
src_zip = os.path.join(code, "src.zip")
sys.path.insert(0, code if os.path.isdir(os.path.join(code, "src")) else src_zip)
from src.features import windows, specs  # noqa: E402

summary["import"] = {"windows": windows.__file__, "team_stats": len(specs.TEAM), "player_stats": len(specs.PLAYER)}

import pandas as pd  # noqa: E402
import pyarrow  # noqa: E402

g = pd.read_parquet(os.path.join(feat, "game_features.parquet"))
p = pd.read_parquet(os.path.join(feat, "player_features.parquet"), columns=["game_id", "player_id", "min", "pts"])
summary["tables"] = {"game_features": list(g.shape), "player_rows": len(p), "pandas": pd.__version__,
                     "pyarrow": pyarrow.__version__, "python": sys.version.split()[0]}
print(json.dumps(summary, indent=2))
if summary["features"]["problems"] or summary["code"]["problems"]:
    sys.exit("K3 CHECK FAILED")
print("K3 CHECK PASSED")
