"""Patient-level bootstrap stats for LS-Net base vs MCG-TTA on BraTS.

Replicates the evaluate.py subject aggregation (mean of per-slice probs ->
argmax) and computes:
  - per-seed patient accuracy / macro-F1 / LGG recall with 95% bootstrap CI
  - paired per-seed delta (MCG-TTA - base) with bootstrap CI
  - pooled across-seed stats

Usage:
  python paper_revision/scripts/brats_patient_stats.py \
      --out paper_revision/R9_s456_table3
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(0)
N_BOOT = 10000


def subject_pred(pred_csv: Path) -> pd.DataFrame:
    df = pd.read_csv(pred_csv)
    prob_cols = [c for c in df.columns if c.startswith("prob_")]
    ycol = "y_true" if "y_true" in df.columns else "label_idx"
    g = df.groupby("subject")
    s_true = g[ycol].first().to_numpy()
    s_prob = g[prob_cols].mean().to_numpy()
    s_pred = s_prob.argmax(1)
    return pd.DataFrame({"y_true": s_true, "y_pred": s_pred})


def patient_metrics(y_true: np.ndarray, y_pred: np.ndarray):
    acc = (y_true == y_pred).mean()
    f1s = []
    for c in np.unique(y_true):
        tp = ((y_pred == c) & (y_true == c)).sum()
        fp = ((y_pred == c) & (y_true != c)).sum()
        fn = ((y_pred != c) & (y_true == c)).sum()
        f1s.append(2 * tp / max(2 * tp + fp + fn, 1))
    lgg_mask = y_true == 1
    lgg_rec = (y_pred[lgg_mask] == 1).mean() if lgg_mask.any() else np.nan
    return acc, float(np.mean(f1s)), float(lgg_rec)


def boot_ci(y_true, y_pred, stat="acc"):
    n = len(y_true)
    vals = np.empty(N_BOOT)
    for b in range(N_BOOT):
        idx = RNG.integers(0, n, n)
        vals[b] = patient_metrics(y_true[idx], y_pred[idx],
                                  )[{"acc": 0, "f1": 1, "lgg": 2}[stat]]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def boot_ci_delta(df_base, df_tta, stat):
    n = len(df_base)
    vals = np.empty(N_BOOT)
    for b in range(N_BOOT):
        idx = RNG.integers(0, n, n)
        mb = patient_metrics(df_base["y_true"].to_numpy()[idx],
                             df_base["y_pred"].to_numpy()[idx])
        mt = patient_metrics(df_tta["y_true"].to_numpy()[idx],
                             df_tta["y_pred"].to_numpy()[idx])
        i = {"acc": 0, "f1": 1, "lgg": 2}[stat]
        vals[b] = mt[i] - mb[i]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--spec", required=True,
                    help="JSON: {seed: {base: <base pred csv>, tta: <tta pred csv>}}")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    spec = json.loads(args.spec)
    rows = []
    for seed, files in spec.items():
        df_b = subject_pred(Path(files["base"]))
        df_t = subject_pred(Path(files["tta"]))
        for tag, df in [("base", df_b), ("mcgtta", df_t)]:
            acc, f1, lgg = patient_metrics(df["y_true"].to_numpy(),
                                           df["y_pred"].to_numpy())
            lo_a, hi_a = boot_ci(df["y_true"].to_numpy(),
                                 df["y_pred"].to_numpy(), "acc")
            lo_f, hi_f = boot_ci(df["y_true"].to_numpy(),
                                 df["y_pred"].to_numpy(), "f1")
            rows.append(dict(seed=seed, policy=tag, patient_acc=acc,
                             acc_ci=f"[{lo_a:.3f},{hi_a:.3f}]",
                             patient_f1=f1,
                             f1_ci=f"[{lo_f:.3f},{hi_f:.3f}]",
                             lgg_recall=lgg))
        d_lo, d_hi = boot_ci_delta(df_b, df_t, "acc")
        f_lo, f_hi = boot_ci_delta(df_b, df_t, "f1")
        rows.append(dict(seed=seed, policy="delta",
                         patient_acc=np.nan,
                         acc_ci=f"[{d_lo:+.3f},{d_hi:+.3f}]",
                         patient_f1=np.nan,
                         f1_ci=f"[{f_lo:+.3f},{f_hi:+.3f}]",
                         lgg_recall=np.nan))
    df = pd.DataFrame(rows)
    df.to_csv(out / "patient_bootstrap.csv", index=False)
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |",
             "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    with open(out / "patient_bootstrap.md", "w") as f:
        f.write("\n".join(lines))
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
