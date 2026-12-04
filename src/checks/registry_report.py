"""Write reports/checkpoint0_registry.md from configs/stat_catalog.csv."""
import pandas as pd


def md(df, index=True):
    """Markdown table without the optional tabulate dependency."""
    df = df.reset_index() if index else df
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(out)


r = pd.read_csv("configs/stat_catalog.csv", keep_default_na=False)
L = []
A = L.append

A("# Checkpoint 0: feature registry\n")
A(f"`configs/stat_catalog.csv`: {len(r)} rows, one per (endpoint, variant, data set, raw column).\n")

A("## Rows per group and keep decision\n")
t = r.pivot_table(index="group", columns="keep", values="raw_column", aggfunc="count", fill_value=0)
A(md(t) + "\n")

stats = r[(r.role == "stat") & (r.keep == "y")]
A("## Kept stats per model (unique canonical names)\n")
A(stats.groupby(["model", "endpoint_group"]).canonical_name.nunique().rename("unique stats").to_frame().pipe(md)
  + "\n")
A("GP and MIN in snapshot rows are kept as denominators (to turn season totals into rates) and are counted above.\n")

for model in ["game", "player", "both"]:
    d = stats[stats.model == model]
    if d.empty:
        continue
    A(f"## Keep list: model = {model}\n")
    for (g, ent, ep, var), dd in d.groupby(["endpoint_group", "entity", "endpoint", "variant"], sort=True):
        A(f"- **group {g} / {ent} / {ep} / {var}**: " + ", ".join(f"`{c}`" for c in dd.canonical_name))
    A("")

A("## Kept keys and labels\n")
for _, x in r[(r.keep == "y") & (r.role != "stat")].drop_duplicates(["raw_column", "role"]).iterrows():
    A(f"- `{x.raw_column}` → `{x.canonical_name}` ({x.role}{'; ' + x.note if x.note else ''})")
A("")

A("## Waiting for your decision (keep = ?)\n")
q = r[r.keep == "?"]
for (ep, var, note), d in q.groupby(["endpoint", "variant", "note"], sort=False):
    A(f"- **{ep} / {var}**: {', '.join(f'`{c}`' for c in dict.fromkeys(d.raw_column))}  \n  {note}")
A("")

A("## Canonical name mapping\n")
A("Every raw name that maps to a different canonical name (alias = hand-written table, manual = override).\n")
m = r[(r.raw_column.str.lower() != r.canonical_name) & r.role.isin(["stat", "key", "label"])]
m = m.groupby(["canonical_name", "naming"]).raw_column.apply(lambda s: ", ".join(sorted(set(s)))).reset_index()
A(md(m, index=False) + "\n")

A("## Drop reasons\n")
A(r[r.keep == "n"].reason.str.replace(r"duplicate of .*", "duplicate of a preferred source", regex=True)
  .value_counts().rename("rows").to_frame().pipe(md) + "\n")
open("reports/checkpoint0_registry.md", "w").write("\n".join(L))
print("wrote reports/checkpoint0_registry.md")
