"""R5 — Statistics package (reviewer 2c, 4c).

Paired bootstrap CIs on accuracy / macro-F1 differences, TOST equivalence
testing at pre-declared margins, McNemar (overall paired correctness only),
patient-level bootstrap CIs on BraTS, and Wilson CIs on LGG patient recall.

    .venv/Scripts/python.exe paper_revision/scripts/paper_stats.py \
        --out paper_revision/R5_statistics
"""

import argparse
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from scipy.stats import chi2

RNG = np.random.default_rng(0)
N_BOOT = 5000

BRATS = {
    42: dict(base="results/runs/20261007_221751_run_all_brats_ft_s42/metrics/lsnet_predictions.csv",
             mcgtta="results/runs/20261011_172742_tta_lsnet_strats_s42/metrics/lsnet_scalempac6_t80_predictions.csv"),
    123: dict(base="results/runs/20261008_154220_run_all_brats_ft_s123/metrics/lsnet_predictions.csv",
             mcgtta="results/runs/20261011_172956_tta_lsnet_strats_s123/metrics/lsnet_scalempac6_t80_predictions.csv"),
}
NICK = {
    42: dict(lsnet="results/runs/20261007_103027_run_all_lsnet_s42_p15/metrics/lsnet_predictions.csv",
             resnet50="results/runs/20261001_150620_run_all_ft/metrics/resnet50_predictions.csv"),
    123: dict(lsnet="results/runs/20261007_110849_run_all_lsnet_s123_p15/metrics/lsnet_predictions.csv",
              resnet50="results/runs/20261002_151329_run_all_ft_s123/metrics/resnet50_predictions.csv"),
    456: dict(lsnet="results/runs/20261007_114750_run_all_lsnet_s456_p15/metrics/lsnet_predictions.csv",
              resnet50="results/runs/20261002_165308_run_all_ft_s456/metrics/resnet50_predictions.csv"),
}


def key_of(p):
    p = Path(str(p))
    return p.parent.name + "/" + p.name


def f1_macro(y_true, y_pred):
    f1s = []
    for c in np.unique(y_true):
        tp = int(((y_pred == c) & (y_true == c)).sum())
        fp = int(((y_pred == c) & (y_true != c)).sum())
        fn = int(((y_pred != c) & (y_true == c)).sum())
        f1s.append(2 * tp / (2 * tp + fp + fn + 1e-9))
    return float(np.mean(f1s))


def boot_ci(stat_fn, n, paired_idx=None):
    stats = np.empty(N_BOOT)
    for b in range(N_BOOT):
        idx = RNG.integers(0, n, n)
        stats[b] = stat_fn(idx)
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def mcnemar(ca, cb):
    b = int(np.sum(ca & ~cb)); c = int(np.sum(~ca & cb))
    stat = (abs(b - c) - 1) ** 2 / (b + c) if b + c else 0.0
    return float(1 - chi2.cdf(stat, 1)) if b + c else 1.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - w, c + w


def subject_table(pred_path):
    """Return per-subject (label_idx, pred) via mean prob voting."""
    df = pd.read_csv(pred_path)
    pcols = [c for c in df.columns if c.startswith("prob_")]
    g = df.groupby("subject")
    y_true = g["label_idx"].first().to_numpy()
    y_pred = g[pcols].mean().to_numpy().argmax(1)
    return y_true, y_pred


def load_pair(paths, key_a, key_b):
    a = pd.read_csv(paths[key_a]); b = pd.read_csv(paths[key_b])
    a["k"] = a["filepath"].apply(key_of); b["k"] = b["filepath"].apply(key_of)
    m = a.merge(b, on="k", suffixes=("_a", "_b"))
    yt_col = next(c for c in ("y_true_a", "label_idx_a", "y_true", "label_idx")
                  if c in m.columns)
    return m, yt_col


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, report = [], []

    # ---------- A. Nickparvar: LS-Net vs ResNet-50 (per seed + pooled) ----------
    report.append("# Statistics report\n")
    report.append("## A. Nickparvar: LS-Net vs ResNet-50 (paired, test N=1052)\n")
    all_ca, all_cb = [], []
    for seed, paths in NICK.items():
        m, yt_col = load_pair(paths, "lsnet", "resnet50")
        ca = (m["y_pred_a"] == m[yt_col]).to_numpy()
        cb = (m["y_pred_b"] == m[yt_col]).to_numpy()
        all_ca.append(ca); all_cb.append(cb)
        n = len(ca)
        d = ca.astype(float) - cb.astype(float)
        lo, hi = boot_ci(lambda i: d[i].mean(), n)
        p = mcnemar(ca, cb)
        tost = {delta: (lo > -delta / 100 and hi < delta / 100)
                for delta in (0.5, 1.0, 2.0)}
        rows.append(dict(task="nickparvar", pair="lsnet-resnet50", seed=seed,
                         metric="delta_acc_pp", point=100 * d.mean(),
                         ci_lo=100 * lo, ci_hi=100 * hi, mcnemar_p=p,
                         tost_equiv_0p5=tost[0.5], tost_equiv_1=tost[1.0],
                         tost_equiv_2=tost[2.0]))
        report.append(f"- seed {seed}: Δacc = {100*d.mean():+.3f} pp "
                      f"95%CI [{100*lo:+.3f}, {100*hi:+.3f}], McNemar p={p:.4f}, "
                      f"TOST equiv @1pp: {tost[1.0]}")
    ca, cb = np.concatenate(all_ca), np.concatenate(all_cb)
    d = ca.astype(float) - cb.astype(float)
    lo, hi = boot_ci(lambda i: d[i].mean(), len(d))
    rows.append(dict(task="nickparvar", pair="lsnet-resnet50", seed="pooled",
                     metric="delta_acc_pp", point=100 * d.mean(),
                     ci_lo=100 * lo, ci_hi=100 * hi,
                     mcnemar_p=mcnemar(ca, cb)))
    report.append(f"- pooled (3x1052): Δacc = {100*d.mean():+.3f} pp "
                  f"95%CI [{100*lo:+.3f}, {100*hi:+.3f}]\n")

    # ---------- B. BraTS slice level: base LS-Net vs MCG-TTA ----------
    report.append("## B. BraTS slice level: LS-Net base vs MCG-TTA\n")
    for seed, paths in BRATS.items():
        m, yt_col = load_pair(paths, "base", "mcgtta")
        yt = m[yt_col].to_numpy()
        pa, pb = m["y_pred_a"].to_numpy(), m["y_pred_b"].to_numpy()
        ca = (pa == yt); cb = (pb == yt)
        n = len(ca)
        d = cb.astype(float) - ca.astype(float)   # mcgtta - base
        lo, hi = boot_ci(lambda i: d[i].mean(), n)
        f1d = np.empty(N_BOOT)
        for bi in range(N_BOOT):
            idx = RNG.integers(0, n, n)
            f1d[bi] = f1_macro(yt[idx], pb[idx]) - f1_macro(yt[idx], pa[idx])
        flo, fhi = np.percentile(f1d, [2.5, 97.5])
        f1_point = f1_macro(yt, pb) - f1_macro(yt, pa)
        rows.append(dict(task="brats_slice", pair="delta_mcgtta-base", seed=seed,
                         metric="delta_acc_pp", point=100 * d.mean(),
                         ci_lo=100 * lo, ci_hi=100 * hi, mcnemar_p=mcnemar(ca, cb)))
        rows.append(dict(task="brats_slice", pair="delta_mcgtta-base", seed=seed,
                         metric="delta_f1_pp", point=100 * f1_point,
                         ci_lo=100 * flo, ci_hi=100 * fhi))
        report.append(f"- seed {seed}: Δacc {100*d.mean():+.2f} pp "
                      f"[{100*lo:+.2f},{100*hi:+.2f}], ΔF1 {100*f1_point:+.2f} pp "
                      f"[{100*flo:+.2f},{100*fhi:+.2f}], McNemar p={mcnemar(ca,cb):.4f}")

    # ---------- C. BraTS patient level (subject bootstrap) ----------
    report.append("\n## C. BraTS patient level (subject bootstrap, 2000x)\n")
    for seed, paths in BRATS.items():
        ya, pa = subject_table(paths["base"])
        yb, pb = subject_table(paths["mcgtta"])
        assert (ya == yb).all()
        n = len(ya)
        acc_a = (pa == ya).mean(); acc_b = (pb == ya).mean()
        f1_a = f1_macro(ya, pa); f1_b = f1_macro(ya, pb)
        boots = np.empty((2000, 4))
        for bi in range(2000):
            idx = RNG.integers(0, n, n)
            boots[bi] = [(pa[idx] == ya[idx]).mean(), (pb[idx] == ya[idx]).mean(),
                         f1_macro(ya[idx], pa[idx]), f1_macro(ya[idx], pb[idx])]
        for j, (name_, pt) in enumerate([("acc_base", acc_a), ("acc_mcgtta", acc_b),
                                         ("f1_base", f1_a), ("f1_mcgtta", f1_b)]):
            lo, hi = np.percentile(boots[:, j], [2.5, 97.5])
            rows.append(dict(task="brats_patient", pair=name_, seed=seed,
                             metric=name_, point=100 * pt,
                             ci_lo=100 * lo, ci_hi=100 * hi))
            report.append(f"- seed {seed} {name_}: {100*pt:.2f}% [{100*lo:.2f},{100*hi:.2f}]")
        dacc = boots[:, 1] - boots[:, 0]
        df1 = boots[:, 3] - boots[:, 2]
        rows.append(dict(task="brats_patient", pair="delta_mcgtta-base", seed=seed,
                         metric="delta_acc_pp", point=100 * (acc_b - acc_a),
                         ci_lo=100 * np.percentile(dacc, 2.5),
                         ci_hi=100 * np.percentile(dacc, 97.5)))
        rows.append(dict(task="brats_patient", pair="delta_mcgtta-base", seed=seed,
                         metric="delta_f1_pp", point=100 * (f1_b - f1_a),
                         ci_lo=100 * np.percentile(df1, 2.5),
                         ci_hi=100 * np.percentile(df1, 97.5)))
        report.append(f"- seed {seed} Δ(mcgtta-base): acc {100*(acc_b-acc_a):+.2f} pp, "
                      f"F1 {100*(f1_b-f1_a):+.2f} pp")

    # ---------- D. LGG recall Wilson CIs ----------
    report.append("\n## D. LGG patient recall Wilson 95% CIs\n")
    for seed, paths in BRATS.items():
        for variant in ("base", "mcgtta"):
            yt, yp = subject_table(paths[variant])
            lgg = yt == 1
            k = int((yp[lgg] == 1).sum()); n = int(lgg.sum())
            p, lo, hi = wilson(k, n)
            rows.append(dict(task="lgg_recall", pair=variant, seed=seed,
                             metric="wilson_recall", point=100 * p,
                             ci_lo=100 * lo, ci_hi=100 * hi, n=f"{k}/{n}"))
            report.append(f"- seed {seed} {variant}: {k}/{n} = {100*p:.1f}% "
                          f"Wilson [{100*lo:.1f},{100*hi:.1f}]")
    for variant in ("base", "mcgtta"):
        k_tot = n_tot = 0
        for seed, paths in BRATS.items():
            yt, yp = subject_table(paths[variant])
            lgg = yt == 1
            k_tot += int((yp[lgg] == 1).sum()); n_tot += int(lgg.sum())
        p, lo, hi = wilson(k_tot, n_tot)
        rows.append(dict(task="lgg_recall", pair=variant, seed="pooled",
                         metric="wilson_recall", point=100 * p,
                         ci_lo=100 * lo, ci_hi=100 * hi, n=f"{k_tot}/{n_tot}"))
        report.append(f"- pooled {variant} (2 seeds): {k_tot}/{n_tot} = {100*p:.1f}% "
                      f"Wilson [{100*lo:.1f},{100*hi:.1f}]")

    pd.DataFrame(rows).to_csv(out_dir / "stats_summary.csv", index=False)
    (out_dir / "stats_report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"\nWrote {out_dir}")


if __name__ == "__main__":
    main()
