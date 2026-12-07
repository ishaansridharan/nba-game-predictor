"""Phase K4: run kaggle/train/train.ipynb on Kaggle (private, internet off) and bring the results back.

    python -m src.publish.kaggle_train validate   # tune on the validation season; writes configs/k4_choices.json
    python -m src.publish.kaggle_train test       # score the test seasons once with the committed choices

Before pushing, checks that the code dataset last uploaded (data/kaggle_upload/code/provenance.json) matches the
committed src/ and configs/, and passes that commit to the notebook, which refuses to run on any other version.
The test stage also requires configs/k4_choices.json in that commit.

Results: every output file goes to data/kaggle_output/k4_<stage>/; the reports (markdown, csv, json, the run log)
are copied to reports/ with the Kaggle username replaced by <kaggle-user>. The validate stage's k4_choices.json is
also copied to configs/k4_choices.json (commit it and upload the code dataset before the test stage).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import time

from src.publish.kaggle_datasets import git, kaggle, username

TEMPLATE = "kaggle/train"
FOLDER = "data/kaggle_upload/k4_train"
OUTPUT = "data/kaggle_output"
SLUG = "nba-predictor-k4-train"
POLL_SECONDS, MAX_HOURS = 60, 8


def uploaded_commit(stage: str) -> str:
    prov = json.load(open("data/kaggle_upload/code/provenance.json"))
    commit = prov["git_commit"]
    dirty = git("status", "--porcelain", "--", "src", "configs", "kaggle")
    changed = git("diff", "--name-only", commit, "HEAD", "--", "src", "configs", "kaggle")
    if dirty or changed:
        raise SystemExit("the code dataset is out of date: commit, then `python -m src.publish.kaggle_datasets stage "
                         f"--only code` and `upload --only code`.\n{dirty}\n{changed}")
    if stage == "test" and "configs/k4_choices.json" not in git("ls-tree", "-r", "--name-only", commit, "configs"):
        raise SystemExit("configs/k4_choices.json is not in the uploaded code: run the validate stage first")
    return commit[:12]


def prepare(user: str, stage: str, commit: str) -> None:
    shutil.rmtree(FOLDER, ignore_errors=True)
    os.makedirs(FOLDER)
    nb = json.load(open(os.path.join(TEMPLATE, "train.ipynb")))
    params = next(c for c in nb["cells"] if c["cell_type"] == "code" and any("STAGE =" in l for l in c["source"]))
    params["source"] = [f'STAGE = "{stage}"      # set by src/publish/kaggle_train.py\n',
                        f'EXPECTED_COMMIT = "{commit}"\n']
    json.dump(nb, open(os.path.join(FOLDER, "train.ipynb"), "w"), indent=1)
    meta = open(os.path.join(TEMPLATE, "kernel-metadata.json")).read().replace("<kaggle-user>", user)
    open(os.path.join(FOLDER, "kernel-metadata.json"), "w").write(meta)


def wait(ref: str) -> str:
    start = time.time()
    while time.time() - start < MAX_HOURS * 3600:
        time.sleep(POLL_SECONDS)
        st = kaggle("kernels", "status", ref, check=False).stdout.strip()
        print(f"{(time.time() - start) / 60:5.0f} min  {st.split('status')[-1].strip()}", flush=True)
        if any(w in st.lower() for w in ("complete", "error", "cancel")):
            return st
    return "timed out waiting"


def collect(user: str, ref: str, stage: str) -> None:
    out = os.path.join(OUTPUT, f"k4_{stage}")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    kaggle("kernels", "output", ref, "-p", out, check=False)
    os.makedirs("reports", exist_ok=True)
    text = ""
    for p in glob.glob(os.path.join(out, "*.log")):
        raw = open(p).read()
        try:   # Kaggle logs are a JSON list of {"stream_name", "data"}
            text += "".join(e.get("data", "") for e in json.loads(raw))
        except (ValueError, AttributeError):
            text += raw
    open(f"reports/k4_{stage}.log", "w").write(text.replace(user, "<kaggle-user>"))
    for p in sorted(glob.glob(os.path.join(out, f"k4_{stage}*")) + glob.glob(os.path.join(out, "k4_choices.json"))):
        if p.endswith((".md", ".csv", ".json")):
            dst = os.path.join("reports", os.path.basename(p))
            open(dst, "w").write(open(p).read().replace(user, "<kaggle-user>"))
            print("->", dst)
    if stage == "validate" and os.path.exists(os.path.join(out, "k4_choices.json")):
        shutil.copy2(os.path.join(out, "k4_choices.json"), "configs/k4_choices.json")
        print("-> configs/k4_choices.json (commit it, then upload the code dataset before the test stage)")
    print(text[-2500:].replace(user, "<kaggle-user>"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["validate", "test"])
    ap.add_argument("--collect-only", action="store_true", help="only download the last run's output")
    a = ap.parse_args()
    user = username()
    ref = f"{user}/{SLUG}"
    if not a.collect_only:
        commit = uploaded_commit(a.stage)
        prepare(user, a.stage, commit)
        print(kaggle("kernels", "push", "-p", FOLDER).stdout.strip().replace(user, "<kaggle-user>"))
        print(wait(ref).replace(user, "<kaggle-user>"))
    collect(user, ref, a.stage)


if __name__ == "__main__":
    main()
