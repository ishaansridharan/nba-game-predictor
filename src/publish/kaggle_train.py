"""Run kaggle/train/train.ipynb on Kaggle (private, internet off) and bring the results back (K4-K5).

    python -m src.publish.kaggle_train validate   # tune on the validation season; writes configs/k4_choices.json
    python -m src.publish.kaggle_train test       # score the test seasons once with the committed choices
    python -m src.publish.kaggle_train validate --tag k5 --only game     # K5: game model only
    python -m src.publish.kaggle_train final --tag k5 --choices configs/k5_choices.json   # fit and save models
    python -m src.publish.kaggle_train validate --tag k6 --frozen configs/k5_choices.json # K6: tune networks only
    python -m src.publish.kaggle_train test --tag k6        # K6: networks and K5 models scored on the same rows

Before pushing, checks that the code dataset last uploaded (data/kaggle_upload/code/provenance.json) matches the
committed src/ and configs/, and passes that commit to the notebook, which refuses to run on any other version.
The test stage also requires configs/k4_choices.json in that commit.

Results: every output file goes to data/kaggle_output/<tag>_<stage>/ (the final stage's models in models/); the
reports (markdown, csv, json, the run log) are copied to reports/ with the Kaggle username replaced by
<kaggle-user>. The validate stage's <tag>_choices.json is also copied to configs/ (commit it and upload the code
dataset before the next stage).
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


def uploaded_commit(stage: str, choices: str = "configs/k4_choices.json", frozen: str | None = None) -> str:
    prov = json.load(open("data/kaggle_upload/code/provenance.json"))
    commit = prov["git_commit"]
    dirty = git("status", "--porcelain", "--", "src", "configs", "kaggle")
    changed = git("diff", "--name-only", commit, "HEAD", "--", "src", "configs", "kaggle")
    if dirty or changed:
        raise SystemExit("the code dataset is out of date: commit, then `python -m src.publish.kaggle_datasets stage "
                         f"--only code` and `upload --only code`.\n{dirty}\n{changed}")
    if stage in ("test", "final") and choices not in git("ls-tree", "-r", "--name-only", commit, "configs"):
        raise SystemExit(f"{choices} is not in the uploaded code: run the validate stage first")
    if frozen and frozen not in git("ls-tree", "-r", "--name-only", commit, "configs"):
        raise SystemExit(f"{frozen} is not in the uploaded code")
    return commit[:12]


def prepare(user: str, params: dict, template: str = TEMPLATE, folder: str = FOLDER,
            notebook: str = "train.ipynb") -> None:
    """Copy a notebook and its kernel metadata to `folder`, setting the parameters cell (the first code cell that
    assigns EXPECTED_COMMIT) to `params` and the Kaggle username in the metadata."""
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    nb = json.load(open(os.path.join(template, notebook)))
    cell = next(c for c in nb["cells"] if c["cell_type"] == "code"
                and any("EXPECTED_COMMIT =" in l for l in c["source"]))
    cell["source"] = ["# set by src/publish when pushed\n"] + [f"{k} = {v!r}\n" for k, v in params.items()]
    json.dump(nb, open(os.path.join(folder, notebook), "w"), indent=1)
    meta = open(os.path.join(template, "kernel-metadata.json")).read().replace("<kaggle-user>", user)
    open(os.path.join(folder, "kernel-metadata.json"), "w").write(meta)


def wait(ref: str, poll: int = POLL_SECONDS) -> str:
    start = time.time()
    while time.time() - start < MAX_HOURS * 3600:
        time.sleep(poll)
        r = kaggle("kernels", "status", ref, check=False)
        st = r.stdout.strip()
        shown = st.split("status")[-1].strip() if st else f"(status check failed: {r.stderr.strip()[-200:]})"
        print(f"{(time.time() - start) / 60:5.0f} min  {shown}", flush=True)
        if any(w in st.lower() for w in ("complete", "error", "cancel")):
            return st
    return "timed out waiting"


# What the notebooks' input checks say when Kaggle mounted an older version of a dataset than the one just uploaded.
# Kaggle reports a new version "ready" before notebooks get it (seen 2026-12-08 with the code and upcoming datasets).
STALE_INPUT = ("has the new version finished processing", "upcoming dataset is run", "models dataset was made at")


def log_text(out: str) -> str:
    text = ""
    for p in glob.glob(os.path.join(out, "*.log")):
        raw = open(p).read()
        try:   # Kaggle logs are a JSON list of {"stream_name", "data"}
            text += "".join(e.get("data", "") for e in json.loads(raw))
        except (ValueError, AttributeError):
            text += raw
    return text


def push_and_wait(user: str, folder: str, ref: str, poll: int = POLL_SECONDS, tries: int = 4,
                  delay: int = 120) -> str:
    """Push the notebook and wait for it. If it stopped because an input dataset was still the previous version,
    push it again after `delay` seconds (at most `tries` runs)."""
    for attempt in range(1, tries + 1):
        print(kaggle("kernels", "push", "-p", folder).stdout.strip().replace(user, "<kaggle-user>"))
        st = wait(ref, poll)
        print(st.replace(user, "<kaggle-user>"))
        if "error" not in st.lower():
            return st
        tmp = os.path.join(OUTPUT, "_failed_run")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        kaggle("kernels", "output", ref, "-p", tmp, check=False)
        if not any(s in log_text(tmp) for s in STALE_INPUT) or attempt == tries:
            return st
        print(f"an input dataset was still the previous version (run {attempt} of {tries}): pushing again in "
              f"{delay} s", flush=True)
        time.sleep(delay)
    return st


def collect_output(user: str, ref: str, out: str) -> str:
    """Download a kernel's output files into `out`; returns its log text with the username masked."""
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    kaggle("kernels", "output", ref, "-p", out, check=False)
    text = log_text(out).replace(user, "<kaggle-user>")
    open(os.path.join(out, "run.log"), "w").write(text)
    if not glob.glob(os.path.join(out, "predictions_*.csv")) and "predict" in ref:
        raise SystemExit(f"the prediction notebook wrote no predictions; log:\n{text[-3000:]}")
    return text


def collect(user: str, ref: str, stage: str, tag: str = "k4") -> None:
    out = os.path.join(OUTPUT, f"{tag}_{stage}")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    kaggle("kernels", "output", ref, "-p", out, check=False)
    os.makedirs("reports", exist_ok=True)
    text = log_text(out)
    open(f"reports/{tag}_{stage}.log", "w").write(text.replace(user, "<kaggle-user>"))
    for p in sorted(glob.glob(os.path.join(out, f"{tag}_{stage}*")) +
                    glob.glob(os.path.join(out, f"{tag}_choices.json")) +
                    glob.glob(os.path.join(out, "models", "models_manifest.json"))):
        if p.endswith((".md", ".csv", ".json")):
            name = os.path.basename(p) if "models" not in p else f"{tag}_models_manifest.json"
            dst = os.path.join("reports", name)
            open(dst, "w").write(open(p).read().replace(user, "<kaggle-user>"))
            print("->", dst)
    if stage == "validate" and os.path.exists(os.path.join(out, f"{tag}_choices.json")):
        shutil.copy2(os.path.join(out, f"{tag}_choices.json"), f"configs/{tag}_choices.json")
        print(f"-> configs/{tag}_choices.json (commit it, then upload the code dataset before the next stage)")
    print(text[-2500:].replace(user, "<kaggle-user>"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["validate", "test", "final"])
    ap.add_argument("--tag", default="k4")
    ap.add_argument("--only", choices=["game", "player"])
    ap.add_argument("--choices", default=None, help="choices file (default configs/<tag>_choices.json)")
    ap.add_argument("--frozen", default=None, help="validate: keep this choices file's non-network settings")
    ap.add_argument("--collect-only", action="store_true", help="only download the last run's output")
    a = ap.parse_args()
    choices = a.choices or f"configs/{a.tag}_choices.json"
    user = username()
    ref = f"{user}/{SLUG}"
    if not a.collect_only:
        commit = uploaded_commit(a.stage, choices, a.frozen)
        prepare(user, {"STAGE": a.stage, "EXPECTED_COMMIT": commit, "TAG": a.tag, "ONLY": a.only,
                       "CHOICES": choices, "FROZEN": a.frozen})
        push_and_wait(user, FOLDER, ref)
    collect(user, ref, a.stage, a.tag)


if __name__ == "__main__":
    main()
