"""Phase K3: package the features and the code as two private Kaggle datasets.

    python -m src.publish.kaggle_datasets stage            # build the upload folders under data/kaggle_upload/
    python -m src.publish.kaggle_datasets upload -m "..."  # create each dataset, or add a new version
    python -m src.publish.kaggle_datasets check            # list the files Kaggle holds and compare sizes
    add --only code (or --only features) to stage / upload one dataset: code changes don't re-send the 818 MB

Datasets (private, owner = the account of the token):
  <user>/nba-predictor-features  game_features.parquet, player_features.parquet, features_manifest.csv,
                                 features.yaml, provenance.json
  <user>/nba-predictor-code      src/, configs/, kaggle/ and the requirements files as committed (git archive),
                                 provenance.json

provenance.json records the git commit (staging refuses uncommitted changes to src/ or configs/), the pinned
Kaggle source dataset and version, the build time, and each file's size and sha256.

The API token comes from .env (KAGGLE_API_TOKEN) and is passed only to the kaggle CLI's environment; it is never
printed or written anywhere else. Tabular files are uploaded as they are (--keep-tabular), not converted to CSV.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

import yaml

ROOT = "data/kaggle_upload"
KAGGLE = os.path.join(os.path.dirname(sys.executable), "kaggle")
FEATURE_FILES = ["data/processed/game_features.parquet", "data/processed/player_features.parquet",
                 "configs/features_manifest.csv", "configs/features.yaml"]
CODE_PATHS = ["src", "configs", "kaggle", "requirements.txt", "requirements-kaggle.txt"]
DATASETS = {
    "features": dict(slug="nba-predictor-features", title="NBA predictor features",
                     subtitle="Pre-game features for NBA game and player models, 2013-14 to 2026-27"),
    "code": dict(slug="nba-predictor-code", title="NBA predictor code",
                 subtitle="Source code that builds and uses the NBA predictor features"),
}


def token() -> str:
    """KAGGLE_API_TOKEN from the environment or .env (tolerates spaces around '=' and quotes)."""
    if os.environ.get("KAGGLE_API_TOKEN"):
        return os.environ["KAGGLE_API_TOKEN"]
    for line in open(".env"):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "KAGGLE_API_TOKEN":
            return value.strip().strip("'\"")
    raise SystemExit("KAGGLE_API_TOKEN not found in the environment or .env")


def kaggle(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = {**os.environ, "KAGGLE_API_TOKEN": token()}
    r = subprocess.run([KAGGLE, *args], env=env, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"kaggle {' '.join(args[:2])} failed:\n{r.stdout}\n{r.stderr}")
    return r


def username() -> str:
    for line in kaggle("config", "view").stdout.splitlines():
        if "username" in line:
            return line.split(":", 1)[1].strip()
    raise SystemExit("could not read the Kaggle username")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance(folder: str) -> dict:
    src = yaml.safe_load(open("configs/kaggle_source.yaml"))
    files = {}
    for dirpath, _, names in os.walk(folder):
        for n in sorted(names):
            p = os.path.join(dirpath, n)
            if n in ("dataset-metadata.json", "provenance.json"):
                continue
            files[os.path.relpath(p, folder)] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
    return {"git_commit": git("rev-parse", "HEAD"), "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source_dataset": src["ref"], "source_version": src["version"], "files": files}


def stage(user: str, only: list[str]) -> None:
    dirty = git("status", "--porcelain", "--", *CODE_PATHS)
    if dirty:
        raise SystemExit(f"commit these first, so provenance.json names the code that built the upload:\n{dirty}")
    for kind in only:
        meta = DATASETS[kind]
        folder = os.path.join(ROOT, kind)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        if kind == "features":
            for f in FEATURE_FILES:
                dst = os.path.join(folder, os.path.basename(f))
                try:
                    os.link(f, dst)          # large files: hard link instead of copy
                except OSError:
                    shutil.copy2(f, dst)
        else:
            # exactly as committed
            subprocess.run(f"git archive HEAD {' '.join(CODE_PATHS)} | tar -x -C {folder}", shell=True, check=True)
        prov = provenance(folder)
        json.dump(prov, open(os.path.join(folder, "provenance.json"), "w"), indent=2)
        desc = (f"{meta['subtitle']}.\n\nBuilt from git commit {prov['git_commit'][:12]} of the nba-game-predictor "
                f"project, from Kaggle dataset {prov['source_dataset']} version {prov['source_version']} (CC0) and "
                "nba.com box scores. See provenance.json for file checksums.")
        json.dump({"title": meta["title"], "subtitle": meta["subtitle"], "id": f"{user}/{meta['slug']}",
                   "licenses": [{"name": "other"}], "description": desc},
                  open(os.path.join(folder, "dataset-metadata.json"), "w"), indent=2)
        mb = sum(v["bytes"] for v in prov["files"].values()) / 1e6
        print(f"staged {kind}: {len(prov['files'])} files, {mb:.0f} MB -> {folder}")


def exists(ref: str) -> bool:
    r = kaggle("datasets", "files", ref, check=False)
    return r.returncode == 0 and "404" not in (r.stdout + r.stderr) and "not found" not in (r.stdout + r.stderr).lower()


def upload(user: str, message: str, only: list[str]) -> None:
    for kind in only:
        meta = DATASETS[kind]
        folder = os.path.join(ROOT, kind)
        if not os.path.exists(os.path.join(folder, "provenance.json")):
            raise SystemExit(f"{folder} is not staged; run `stage` first")
        ref = f"{user}/{meta['slug']}"
        common = ["-p", folder, "--keep-tabular", "--dir-mode", "zip"]
        if exists(ref):
            print(f"{ref}: new version")
            r = kaggle("datasets", "version", *common, "-m", message)
        else:
            print(f"{ref}: creating (private)")
            r = kaggle("datasets", "create", *common)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "(no output)")


def publish_folder(user: str, slug: str, title: str, subtitle: str, folder: str, message: str,
                   extra: dict | None = None) -> None:
    """Upload any folder as a private dataset (create, or new version): writes provenance.json (git commit, files'
    sizes and sha256, plus `extra`) and dataset-metadata.json first. Used for the models and upcoming-game rows."""
    prov = provenance(folder)
    prov.update(extra or {})
    json.dump(prov, open(os.path.join(folder, "provenance.json"), "w"), indent=2)
    desc = f"{subtitle}.\n\nBuilt by git commit {prov['git_commit'][:12]} of the nba-game-predictor project."
    json.dump({"title": title, "subtitle": subtitle, "id": f"{user}/{slug}", "licenses": [{"name": "other"}],
               "description": desc}, open(os.path.join(folder, "dataset-metadata.json"), "w"), indent=2)
    ref = f"{user}/{slug}"
    common = ["-p", folder, "--keep-tabular", "--dir-mode", "zip"]
    if exists(ref):
        r = kaggle("datasets", "version", *common, "-m", message)
    else:
        r = kaggle("datasets", "create", *common)
    print(f"{slug}: " + (r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "(no output)").replace(user,
                                                                                                         "<kaggle-user>"))


def wait_ready(user: str, slug: str, timeout_s: int = 900) -> None:
    """Block until Kaggle has processed the latest version of the dataset."""
    import time
    start = time.time()
    while time.time() - start < timeout_s:
        st = kaggle("datasets", "status", f"{user}/{slug}", check=False).stdout.strip()
        if st == "ready":
            return
        time.sleep(15)
    raise SystemExit(f"{slug} not ready after {timeout_s} s")


def check(user: str) -> None:
    for kind, meta in DATASETS.items():
        ref = f"{user}/{meta['slug']}"
        print(f"== {ref}: {kaggle('datasets', 'status', ref, check=False).stdout.strip()}")
        print(kaggle("datasets", "files", ref, check=False).stdout.strip())


def publish_models(user: str, run_dir: str, message: str) -> None:
    """Publish a final-stage run's models/ as the private dataset nba-predictor-models (hard links in
    data/kaggle_upload/models, so nothing is copied). Provenance: the training run's code and features commits."""
    src = os.path.join(run_dir, "models")
    man = json.load(open(os.path.join(src, "models_manifest.json")))
    run = json.load(open(glob.glob(os.path.join(run_dir, "*_final_run.json"))[0]))
    if man.get("player_frac"):
        raise SystemExit("these models were fit on sampled player rows (smoke run): not publishing")
    stage_dir = os.path.join("data/kaggle_upload", "models")
    shutil.rmtree(stage_dir, ignore_errors=True)
    os.makedirs(stage_dir)
    for f in os.listdir(src):
        os.link(os.path.join(src, f), os.path.join(stage_dir, f))
    publish_folder(user, "nba-predictor-models", "NBA predictor models",
                   "Fitted NBA game and player models of the nba-game-predictor project", stage_dir, message,
                   extra={"trained_by_code_commit": run["code_commit"], "features_commit": run["features_commit"],
                          "fit_seasons": man["fit_seasons"], "primary": man["primary"]})
    wait_ready(user, "nba-predictor-models")
    print("nba-predictor-models ready")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["stage", "upload", "check", "models"])
    ap.add_argument("--run-dir", default="data/kaggle_output/k6_final", help="models: the final-stage output folder")
    ap.add_argument("-m", "--message", default="update")
    ap.add_argument("--only", choices=list(DATASETS), help="stage / upload just this dataset")
    a = ap.parse_args()
    user = username()
    only = [a.only] if a.only else list(DATASETS)
    {"stage": lambda: stage(user, only), "upload": lambda: upload(user, a.message, only),
     "check": lambda: check(user), "models": lambda: publish_models(user, a.run_dir, a.message)}[a.step]()


if __name__ == "__main__":
    main()
