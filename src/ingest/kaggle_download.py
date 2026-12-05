"""Download a pinned version of a public Kaggle dataset into data/raw/kaggle/<owner>/<slug>/v<version>/.

    python -m src.ingest.kaggle_download eoinamoore/historical-nba-data-and-player-box-scores --version 566 \
        --files Games.csv PlayerStatistics.csv ...

Public datasets can be downloaded without a Kaggle token. Every file is requested at the same pinned version, so the
files are consistent with each other. Writes manifest.json (version, sizes, sha256) next to the files; a file already
present with a matching size is not downloaded again. Downloaded files are data only: they are read, never executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from datetime import datetime, timezone

import requests

API = "https://www.kaggle.com/api/v1"
ROOT = "data/raw/kaggle"


def metadata(ref: str) -> dict:
    r = requests.get(f"{API}/datasets/view/{ref}", timeout=30)
    r.raise_for_status()
    return r.json()


def file_list(ref: str) -> dict[str, int]:
    r = requests.get(f"{API}/datasets/list/{ref}", timeout=30)
    r.raise_for_status()
    return {f["name"]: int(f.get("totalBytes", 0)) for f in r.json()["datasetFiles"]}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(ref: str, version: int, files: list[str]) -> str:
    meta = metadata(ref)
    live = meta["currentVersionNumber"]
    if live != version:
        print(f"note: live version is {live}; downloading pinned version {version}")
    out = os.path.join(ROOT, ref, f"v{version}")
    os.makedirs(out, exist_ok=True)
    manifest_path = os.path.join(out, "manifest.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {
        "ref": ref, "version": version, "license": meta.get("licenseName"),
        "dataset_last_updated": meta.get("lastUpdated"), "files": {}}
    for name in files:
        path = os.path.join(out, name)
        if name in manifest["files"] and os.path.exists(path) and os.path.getsize(path) == manifest["files"][name]["bytes"]:
            print(f"  cached {name}")
            continue
        t0 = time.time()
        url = f"{API}/datasets/download/{ref}/{name}?datasetVersionNumber={version}"
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            tmp = path + ".part"
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        os.replace(tmp, path)
        size = os.path.getsize(path)
        manifest["files"][name] = {"bytes": size, "sha256": sha256(path),
                                   "downloaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        json.dump(manifest, open(manifest_path, "w"), indent=2)
        print(f"  {name}: {size / 1e6:.1f} MB in {time.time() - t0:.0f}s", flush=True)
        time.sleep(1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("--version", type=int, required=True)
    ap.add_argument("--files", nargs="+", required=True)
    a = ap.parse_args(argv)
    print(download(a.ref, a.version, a.files))


if __name__ == "__main__":
    main()
