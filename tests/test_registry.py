"""Checks on configs/stat_catalog.csv (the feature registry)."""
import csv
from collections import Counter, defaultdict

import pytest

REGISTRY = "configs/stat_catalog.csv"
CATALOG = "docs/nba_api_stat_catalog.csv"


@pytest.fixture(scope="module")
def rows():
    return list(csv.DictReader(open(REGISTRY)))


def test_covers_every_column_of_the_original_catalog(rows):
    have = {(r["endpoint"], r["raw_column"]) for r in rows}
    missing = []
    for c in csv.DictReader(open(CATALOG)):
        for part in c["endpoints"].split("; "):
            endpoint = part.split("[")[0]
            if (endpoint, c["column"]) not in have:
                missing.append((endpoint, c["column"]))
    assert not missing, missing[:20]


def test_keep_values_and_explanations(rows):
    for r in rows:
        assert r["keep"] in ("y", "n", "?"), r
        if r["keep"] == "n":
            assert r["reason"], r
        if r["keep"] == "?":
            assert r["note"], r


def test_every_column_has_a_canonical_name(rows):
    assert not [r for r in rows if r["naming"] == "UNMAPPED" or not r["canonical_name"]]


def test_canonical_names_unique_within_a_dataset(rows):
    seen = defaultdict(list)
    for r in rows:
        seen[(r["endpoint"], r["variant"], r["dataset"], r["canonical_name"])].append(r["raw_column"])
    clashes = {k: v for k, v in seen.items() if len(v) > 1}
    assert not clashes, list(clashes.items())[:10]


def test_one_kept_source_per_stat_and_entity(rows):
    kept = Counter((r["canonical_name"], r["entity"]) for r in rows
                   if r["keep"] == "y" and r["role"] == "stat" and "denominator" not in r["note"])
    assert not {k: n for k, n in kept.items() if n > 1}


def test_drop_rules(rows):
    for r in rows:
        if r["role"] == "rank" or r["endpoint_group"] in ("4", "dead"):
            assert r["keep"] == "n", r
        if r["canonical_name"].startswith(("e_", "sp_work_")) or r["canonical_name"] in (
                "pace_per40", "nba_fantasy_pts", "wnba_fantasy_pts", "fp_high_score"):
            assert r["keep"] == "n", r


def test_group1_preferred_over_group3(rows):
    g1 = {(r["canonical_name"], r["entity"]) for r in rows if r["endpoint_group"] == "1" and r["keep"] == "y"
          and r["role"] == "stat"}
    bad = [r for r in rows if r["endpoint_group"] == "3" and r["keep"] == "y" and r["role"] == "stat"
           and "denominator" not in r["note"] and (r["canonical_name"], r["entity"]) in g1]
    assert not bad, bad[:5]
