"""Run kaggle/k3_check/check.py as a private Kaggle script (internet off) and save its log.

    python -m src.publish.kaggle_check

The kernel metadata is generated in data/kaggle_upload/k3_kernel/ (the Kaggle username is not committed).
Writes reports/k3_kaggle_check.log.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import time

from src.publish.kaggle_datasets import DATASETS, kaggle, username

FOLDER = "data/kaggle_upload/k3_kernel"
SLUG = "nba-predictor-k3-check"


def main():
    user = username()
    shutil.rmtree(FOLDER, ignore_errors=True)
    os.makedirs(FOLDER)
    shutil.copy2("kaggle/k3_check/check.py", FOLDER)
    json.dump({"id": f"{user}/{SLUG}", "title": SLUG, "code_file": "check.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": False, "enable_internet": False,
               "dataset_sources": [f"{user}/{d['slug']}" for d in DATASETS.values()],
               "competition_sources": [], "kernel_sources": []},
              open(os.path.join(FOLDER, "kernel-metadata.json"), "w"), indent=2)
    print(kaggle("kernels", "push", "-p", FOLDER).stdout.strip())
    ref = f"{user}/{SLUG}"
    for _ in range(60):  # up to 30 minutes
        time.sleep(30)
        st = kaggle("kernels", "status", ref, check=False).stdout.strip()
        print(st)
        if any(w in st.lower() for w in ("complete", "error", "cancel")):
            break
    out = os.path.join(FOLDER, "output")
    os.makedirs(out, exist_ok=True)
    kaggle("kernels", "output", ref, "-p", out, check=False)
    logs = glob.glob(os.path.join(out, "*.log")) + glob.glob(os.path.join(out, "*.txt"))
    text = ""
    for p in logs:
        raw = open(p).read()
        try:  # Kaggle logs are a JSON list of {"stream_name", "data"}
            text += "".join(e.get("data", "") for e in json.loads(raw))
        except (ValueError, AttributeError):
            text += raw
    os.makedirs("reports", exist_ok=True)
    text = text.replace(user, "<kaggle-user>")   # keep the username out of the repo
    open("reports/k3_kaggle_check.log", "w").write(text or f"(no log found in {out}: {os.listdir(out)})")
    print(text[-3000:] if text else f"no log; files: {os.listdir(out)}")


if __name__ == "__main__":
    main()
