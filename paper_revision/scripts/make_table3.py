"""Compile the full 3-seed BraTS Table III from *_test_metrics.json /
*_subject_metrics.json in the three canonical run dirs.

Usage:
  python paper_revision/scripts/make_table3.py \
      --s42 <run_dir> --s123 <run_dir> --s456 <run_dir> --out <dir>
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

METRICS = ["accuracy", "f1_macro", "auc_macro", "subject_acc", "subject_f1"]


def collect(run_dir: Path, seed: str):
    rows = {}
    mdir = run_dir / "metrics"
    for f in sorted(mdir.glob("*_test_metrics.json")):
        model = f.name.replace("_test_metrics.json", "")
        d = json.load(open(f))
        row = {"model": model, "seed": seed,
               "accuracy": d.get("accuracy"), "f1_macro": d.get("f1_macro"),
               "auc_macro": d.get("auc_macro")}
        sj = mdir / f"{model}_subject_metrics.json"
        if sj.exists():
            s = json.load(open(sj))
            row["subject_acc"] = s.get("accuracy")
            row["subject_f1"] = s.get("f1_macro")
            row["lgg_caught"] = s.get("lgg_caught")
            row["lgg_support"] = s.get("lgg_support")
            if row["lgg_caught"] is None and s.get("lgg_recall") is not None \
                    and s.get("lgg_support"):
                row["lgg_caught"] = round(s["lgg_recall"] * s["lgg_support"])
        rows[model] = row
    return rows


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |",
           "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            vals.append(f"{v:.4f}" if isinstance(v, float) else str(v))
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s42", required=True)
    ap.add_argument("--s123", required=True)
    ap.add_argument("--s456", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    seeds = {"s42": Path(args.s42), "s123": Path(args.s123),
             "s456": Path(args.s456)}
    per_seed = []
    for s, d in seeds.items():
        per_seed += list(collect(d, s).values())
    df = pd.DataFrame(per_seed)
    df.to_csv(out / "table3_per_seed.csv", index=False)

    agg_rows = []
    for model, g in df.groupby("model"):
        row = {"model": model, "n_seeds": len(g)}
        for m in METRICS:
            if m in g and g[m].notna().any():
                v = g[m].dropna()
                row[f"{m}_mean"] = v.mean()
                row[f"{m}_std"] = v.std(ddof=1) if len(v) > 1 else 0.0
        lc, ls_ = g["lgg_caught"].sum(), g["lgg_support"].sum()
        row["lgg_rec_pooled"] = f"{lc}/{ls_} = {lc/ls_:.3f}" if ls_ else ""
        agg_rows.append(row)
    agg = pd.DataFrame(agg_rows).sort_values("f1_macro_mean",
                                             ascending=False)
    agg.to_csv(out / "table3_3seed.csv", index=False)
    with open(out / "table3_3seed.md", "w") as f:
        f.write(df_to_md(agg))
    print(agg.to_string(index=False))


if __name__ == "__main__":
    main()
