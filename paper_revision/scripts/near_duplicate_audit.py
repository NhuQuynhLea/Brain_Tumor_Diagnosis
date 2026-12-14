"""R4 — Nickparvar near-duplicate audit + de-duplicated metrics (reviewer 4a).

1. dHash-256 every image in data/processed/{train,val,test}.csv.
2. For each test image find the nearest training image (Hamming distance).
3. Report flag rates at distance 0 / <=5 / <=10, by class, with a contact
   sheet PNG of sampled (test, train) pairs for visual confirmation.
4. Recompute per-model test metrics on the de-duplicated subset (min dist > 5)
   from existing prediction CSVs across all 3 seeds.

    .venv/Scripts/python.exe paper_revision/scripts/near_duplicate_audit.py \
        --out paper_revision/R4_near_duplicates
"""

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from PIL import Image

# model -> run dir per seed (paper checkpoints, paper_checkpoints_manifest.csv)
RUNS = {
    42: {
        "resnet50": "20261001_150620_run_all_ft",
        "efficientnetb0": "20261001_150620_run_all_ft",
        "mobilenetv2": "20261001_150620_run_all_ft",
        "vgg16": "20261002_104212_train_ft",
        "resnet18": "20261005_163732_run_all",
        "mpac_resnet": "20261005_163732_run_all",
        "lsnet": "20261007_103027_run_all_lsnet_s42_p15",
        "resnet_tiny": "20261006_102217_run_all",
        "mpac_resnet_tiny": "20261007_122552_run_all_tiny_s42_p15",
        "efficientnet_tiny": "20261007_122552_run_all_tiny_s42_p15",
        "mobilenet_tiny": "20261007_122552_run_all_tiny_s42_p15",
    },
    123: {
        "resnet50": "20261002_151329_run_all_ft_s123",
        "efficientnetb0": "20261002_151329_run_all_ft_s123",
        "mobilenetv2": "20261002_151329_run_all_ft_s123",
        "vgg16": "20261002_151329_run_all_ft_s123",
        "resnet18": "20261005_195506_run_all",
        "mpac_resnet": "20261005_195506_run_all",
        "lsnet": "20261007_110849_run_all_lsnet_s123_p15",
        "resnet_tiny": "20261006_182238_run_all_s123",
        "mpac_resnet_tiny": "20261006_182238_run_all_s123",
        "efficientnet_tiny": "20261006_182238_run_all_s123",
        "mobilenet_tiny": "20261006_182238_run_all_s123",
    },
    456: {
        "resnet50": "20261002_165308_run_all_ft_s456",
        "efficientnetb0": "20261002_165308_run_all_ft_s456",
        "mobilenetv2": "20261002_165308_run_all_ft_s456",
        "vgg16": "20261002_165308_run_all_ft_s456",
        "resnet18": "20261005_210255_run_all",
        "mpac_resnet": "20261005_210255_run_all",
        "lsnet": "20261007_114750_run_all_lsnet_s456_p15",
        "resnet_tiny": "20261006_220218_run_all_s456",
        "mpac_resnet_tiny": "20261006_220218_run_all_s456",
        "efficientnet_tiny": "20261006_220218_run_all_s456",
        "mobilenet_tiny": "20261006_220218_run_all_s456",
    },
}


def dhash256(path):
    im = Image.open(path).convert("L").resize((17, 16), Image.LANCZOS)
    a = np.asarray(im, dtype=np.int16)
    return (a[:, :-1] > a[:, 1:]).flatten()


def hash_split(split):
    df = pd.read_csv(f"data/processed/{split}.csv")
    hashes = np.zeros((len(df), 256), dtype=bool)
    for i, p in enumerate(df["filepath"]):
        try:
            hashes[i] = dhash256(p)
        except Exception as e:
            print(f"  hash failed {p}: {e}")
    return df, hashes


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


def contact_sheet(pairs, out_path, n=24, cell=192):
    pairs = pairs[:n]
    cols, rows = 4, (len(pairs) + 3) // 4
    sheet = Image.new("RGB", (cols * cell * 2, rows * cell), "white")
    for i, (tp, trp) in enumerate(pairs):
        try:
            t = Image.open(tp).convert("RGB").resize((cell, cell))
            r = Image.open(trp).convert("RGB").resize((cell, cell))
        except Exception:
            continue
        x, y = (i % cols) * cell * 2, (i // cols) * cell
        sheet.paste(t, (x, y)); sheet.paste(r, (x + cell, y))
    sheet.save(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Hashing train/val/test ...", flush=True)
    df_tr, h_tr = hash_split("train")
    df_val, h_val = hash_split("val")
    df_te, h_te = hash_split("test")

    np.savez_compressed(out_dir / "hash_cache.npz",
                        train=h_tr, val=h_val, test=h_te)

    # nearest train image for every test image
    print("Pairwise distances test->train ...", flush=True)
    best_d = np.zeros(len(df_te), dtype=np.int16)
    best_i = np.zeros(len(df_te), dtype=np.int64)
    for i in range(len(df_te)):
        d = np.count_nonzero(h_tr != h_te[i], axis=1)
        best_d[i] = d.min()
        best_i[i] = d.argmin()

    pairs_df = pd.DataFrame({
        "test_path": df_te["filepath"], "test_label": df_te["label"],
        "train_path": df_tr["filepath"].to_numpy()[best_i],
        "train_label": df_tr["label"].to_numpy()[best_i],
        "hamming": best_d,
    })
    pairs_df.to_csv(out_dir / "near_dup_pairs.csv", index=False)

    summary = {
        "hash": "dHash-256 (17x16 LANCZOS, horizontal diff)",
        "n_test": int(len(df_te)),
        "exact_d0": int((best_d == 0).sum()),
        "within_d5": int((best_d <= 5).sum()),
        "within_d10": int((best_d <= 10).sum()),
        "within_d5_by_label": df_te["label"][best_d <= 5].value_counts().to_dict(),
    }
    print(json.dumps(summary, indent=2))

    flagged = pairs_df[pairs_df["hamming"] <= 5].sample(
        n=min(24, (best_d <= 5).sum()), random_state=0)
    contact_sheet(list(zip(flagged["test_path"], flagged["train_path"])),
                  out_dir / "near_dup_contact_sheet.png")

    # de-duplicated metrics from stored predictions
    df_te = df_te.copy()
    df_te["key"] = df_te["filepath"].apply(key_of)
    dedup_mask = best_d > 5
    rows = []
    for seed, models in RUNS.items():
        for model, run in models.items():
            pred_path = Path("results/runs") / run / "metrics" / f"{model}_predictions.csv"
            if not pred_path.exists():
                print(f"  missing preds: {pred_path}")
                continue
            pdf = pd.read_csv(pred_path)
            pdf["key"] = pdf["filepath"].apply(key_of)
            m = df_te[["key", "label_idx"]].merge(
                pdf[["key", "y_pred"]], on="key", how="inner")
            if len(m) != len(df_te):
                print(f"  {model} s{seed}: joined {len(m)}/{len(df_te)} rows")
            for subset, mask in [("all", np.ones(len(df_te), bool)),
                                 ("dedup", dedup_mask)]:
                rows.append(dict(
                    model=model, seed=seed, subset=subset,
                    n=int(mask.sum()),
                    accuracy=float((m["y_pred"].to_numpy()[mask] ==
                                    m["label_idx"].to_numpy()[mask]).mean()),
                    f1_macro=f1_macro(m["label_idx"].to_numpy()[mask],
                                      m["y_pred"].to_numpy()[mask])))
    res = pd.DataFrame(rows)
    res.to_csv(out_dir / "dedup_metrics.csv", index=False)
    piv = res.pivot_table(index=["model", "seed"], columns="subset",
                          values="accuracy") * 100
    print(piv.round(2).to_string())

    summary["dedup_subset_n"] = int(dedup_mask.sum())
    with open(out_dir / "audit_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Wrote {out_dir}")


if __name__ == "__main__":
    main()
