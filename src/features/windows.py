"""Pre-game rolling windows (steps 3.1 and 3.6).

For every target row (entity, season, game_date) the value of each window is computed from the entity's *played*
games of the same season with game_date strictly earlier (merge_asof, allow_exact_matches=False), so nothing from the
game itself or the same day can enter. Rates are ratios of rolled totals (src/features/specs.py).

Windows: last 5, last 10, season to date, EWM half-life 8 (configs/features.yaml). Each is then blended with the
entity's previous-season value:  (n * this_season + k * last_season) / (n + k),  n = games played this season before
the game. Outputs per stat: <stat>_<window> (blended) and <stat>_last (previous season), plus gp (= n).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _lin(df: pd.DataFrame, combo: dict[str, float]) -> pd.Series:
    out = 0.0
    for c, w in combo.items():
        out = out + w * df[c].astype(float)
    return out


def components(df: pd.DataFrame, spec: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Values to sum per row, and a 0/1 mask of which are present. A ratio's num and den share one mask."""
    vals, mask = {}, {}
    for stat, rule in spec.items():
        if rule[0] == "count":
            x = df[stat].astype(float)
            vals[stat], mask[stat] = x.fillna(0.0), x.notna().astype(float)
            continue
        if rule[0] == "ratio":
            num, den = _lin(df, rule[1]), _lin(df, rule[2])
        else:  # wmean
            den = _lin(df, rule[1])
            num = df[stat].astype(float) * den
        ok = num.notna() & den.notna()
        for part, v in (("n", num), ("d", den)):
            vals[f"{stat}|{part}"], mask[f"{stat}|{part}"] = v.where(ok, 0.0), ok.astype(float)
    return pd.DataFrame(vals, index=df.index), pd.DataFrame(mask, index=df.index)


def derive(means: pd.DataFrame, spec: dict) -> pd.DataFrame:
    """Stat values from component means (count: the mean; ratio and wmean: mean(num) / mean(den))."""
    out = {}
    for stat, rule in spec.items():
        if rule[0] == "count":
            out[stat] = means[stat]
        else:
            d = means[f"{stat}|d"]
            out[stat] = (means[f"{stat}|n"] / d.where(d != 0)).where(np.isfinite(d))
    return pd.DataFrame(out, index=means.index)


def _group_bounds(codes: np.ndarray) -> np.ndarray:
    """Index of the first row of each row's group (rows sorted by group)."""
    start = np.r_[True, codes[1:] != codes[:-1]]
    return np.maximum.accumulate(np.where(start, np.arange(len(codes)), 0))


def window_means(vals: pd.DataFrame, mask: pd.DataFrame, codes: np.ndarray, windows: dict) -> dict[str, pd.DataFrame]:
    """Means of each component after each row, within groups (rows sorted by group, then date). NaN-aware."""
    V, M = vals.to_numpy(float), mask.to_numpy(float)
    gs = _group_bounds(codes)
    i = np.arange(len(codes))
    pos = i - gs
    cV = np.vstack([np.zeros((1, V.shape[1])), np.cumsum(V, axis=0)])
    cM = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M, axis=0)])
    out = {}
    for name, size in windows.items():
        if name.startswith("ewm"):
            a = 0.5 ** (1.0 / float(size))
            scale = a ** (-pos.astype(float))[:, None]               # within-group weights a^(i-j) = a^i / a^j
            cy = np.vstack([np.zeros((1, V.shape[1])), np.cumsum(V * scale, axis=0)])
            cw = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M * scale, axis=0)])
            s, w = cy[i + 1] - cy[gs], cw[i + 1] - cw[gs]
        else:
            lo = gs if size is None else np.maximum(gs, i - int(size) + 1)
            s, w = cV[i + 1] - cV[lo], cM[i + 1] - cM[lo]
        with np.errstate(invalid="ignore", divide="ignore"):
            out[name] = pd.DataFrame(np.where(w > 0, s / np.where(w > 0, w, 1), np.nan), columns=vals.columns,
                                     index=vals.index)
    return out


def blend(x: pd.DataFrame, last: pd.DataFrame, n: np.ndarray, k: float) -> pd.DataFrame:
    n = np.asarray(n, float)[:, None]
    X, L = x.to_numpy(float), last.to_numpy(float)
    b = np.where(np.isnan(X), L, np.where(np.isnan(L), X, (n * X + k * L) / (n + k)))
    return pd.DataFrame(b, columns=x.columns, index=x.index)


def season_totals(played: pd.DataFrame, entity: str, spec: dict) -> pd.DataFrame:
    """Per (entity, season): stat values over the whole season (for <stat>_last)."""
    vals, mask = components(played, spec)
    key = [played[entity].to_numpy(), played["season"].to_numpy()]
    sv, sm = vals.groupby(key).sum(), mask.groupby(key).sum()
    means = sv / sm.where(sm > 0)
    out = derive(means, spec)
    out.index = out.index.set_names([entity, "season"])
    return out.reset_index()


def next_season(s: str) -> str:
    y = int(s[:4]) + 1
    return f"{y}-{str(y + 1)[2:]}"


def pregame_windows(targets: pd.DataFrame, played: pd.DataFrame, entity: str, spec: dict, windows: dict,
                    k: float, prefix: str = "") -> pd.DataFrame:
    """Blended pre-game windows for every target row.

    targets: rows to describe (entity, season, game_date); index is kept.
    played:  the entity's played rows with the stat columns (entity, season, game_date, ...).
    """
    stats = list(spec)
    played = played.copy()
    played["_d"] = pd.to_datetime(played.game_date)
    played = played.sort_values([entity, "season", "_d"], kind="stable")
    last = season_totals(played, entity, spec)
    last["season"] = last.season.map(next_season)
    last = last.rename(columns={s: f"{s}_last" for s in stats})

    pieces = []
    for season, p in played.groupby("season", sort=True):
        t = targets[targets.season == season]
        if t.empty:
            continue
        vals, mask = components(p, spec)
        codes = pd.factorize(p[entity])[0]
        wm = window_means(vals, mask, codes, windows)
        gp = pd.Series(np.arange(len(p)) - _group_bounds(codes) + 1, index=p.index)
        state = pd.concat([p[[entity, "_d"]], gp.rename("gp")] +
                          [derive(m, spec).add_suffix(f"_{w}") for w, m in wm.items()], axis=1)
        tt = t[[entity, "game_date"]].assign(_d=pd.to_datetime(t.game_date), _row=t.index).sort_values("_d")
        m = pd.merge_asof(tt, state.sort_values("_d"), on="_d", by=entity, allow_exact_matches=False)
        m.index = m.pop("_row")
        pieces.append(m.drop(columns=["_d", "game_date"]))
    cols = [entity, "gp"] + [f"{s}_{w}" for w in windows for s in stats]
    pre = (pd.concat(pieces) if pieces else pd.DataFrame(columns=cols)).reindex(targets.index)
    pre[entity] = targets[entity]
    pre["gp"] = pre["gp"].fillna(0)

    lt = targets[[entity, "season"]].merge(last, on=[entity, "season"], how="left")
    lt.index = targets.index
    L = lt[[f"{s}_last" for s in stats]]
    out = {f"{prefix}gp": pre["gp"].astype("float32"), f"{prefix}has_last_season": L.notna().any(axis=1)}
    blocks = [L.add_prefix(prefix).astype("float32")]
    for w in windows:
        x = pre[[f"{s}_{w}" for s in stats]].astype(float)
        b = blend(x, L.set_axis(x.columns, axis=1), pre["gp"].to_numpy(), k)
        blocks.append(b.add_prefix(prefix).astype("float32"))
    return pd.concat([pd.DataFrame(out, index=targets.index)] + blocks, axis=1)
