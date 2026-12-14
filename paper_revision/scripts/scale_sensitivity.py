"""R2 — Scale-sensitivity curves (reviewer 3c).

Evaluate each trained model's test accuracy and prediction flip rate as the
input is rescaled from 0.80 to 1.20. Compares atrous models (lsnet,
mpac_resnet_tiny) against non-atrous models (resnet_tiny, efficientnet_tiny,
mobilenet_tiny, resnet50) on BraTS and Nickparvar test sets.

    .venv/Scripts/python.exe paper_revision/scripts/scale_sensitivity.py \
        --dataset brats --out paper_revision/R2_scale_sensitivity

Outputs: <out>/scale_sensitivity_<dataset>.csv and .../scale_sensitivity_<dataset>.png
"""

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import albumentations as A
import numpy as np
import pandas as pd
import torch
from albumentations.pytorch.transforms import ToTensorV2
from tqdm import tqdm

from src.evaluation.tta import load_raw_images
from src.models.model_factory import build_model
from src.training.checkpoint import load_checkpoint
from src.utils.config import load_config

BRATS_RUN = "results/runs/20261007_221751_run_all_brats_ft_s42"
NICK_MODELS = {
    "lsnet": "results/runs/20261007_103027_run_all_lsnet_s42_p15/models/lsnet/best.pt",
    "mpac_resnet_tiny": "results/runs/20261007_122552_run_all_tiny_s42_p15/models/mpac_resnet_tiny/best.pt",
    "resnet_tiny": "results/runs/20261006_102217_run_all/models/resnet_tiny/best.pt",
    "efficientnet_tiny": "results/runs/20261007_122552_run_all_tiny_s42_p15/models/efficientnet_tiny/best.pt",
    "mobilenet_tiny": "results/runs/20261007_122552_run_all_tiny_s42_p15/models/mobilenet_tiny/best.pt",
    "resnet50": "results/runs/20261001_150620_run_all_ft/models/resnet50/best.pt",
}
DATASETS = {
    "brats": dict(config="configs/config_brats.yaml",
                  manifest="data/external/brats2020/test.csv",
                  models={m: f"{BRATS_RUN}/models/{m}/best.pt" for m in
                          ["lsnet", "mpac_resnet_tiny", "resnet_tiny",
                           "efficientnet_tiny", "mobilenet_tiny", "resnet50"]},
                  atrous={"lsnet", "mpac_resnet_tiny"}),
    "nickparvar": dict(config="configs/config.yaml",
                       manifest="data/processed/test.csv",
                       models=NICK_MODELS,
                       atrous={"lsnet", "mpac_resnet_tiny"}),
}


def eval_transform(cfg, scale):
    h, w = cfg.preprocessing.resize
    tail = [A.Resize(height=h, width=w),
            A.Normalize(mean=cfg.preprocessing.normalize.mean,
                        std=cfg.preprocessing.normalize.std,
                        max_pixel_value=255.0),
            ToTensorV2()]
    if abs(scale - 1.0) < 1e-9:
        return A.Compose(tail)
    return A.Compose([A.Affine(scale=(scale, scale), p=1.0)] + tail)


@torch.no_grad()
def predict_at_scale(model, imgs, tf, device, batch_size=64):
    preds = []
    for i in range(0, len(imgs), batch_size):
        x = torch.stack([tf(image=im)["image"] for im in imgs[i:i + batch_size]])
        p = torch.softmax(model(x.to(device)), dim=1).cpu().numpy()
        preds.append(p)
    return np.concatenate(preds)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=list(DATASETS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--scales", nargs="+", type=float,
                    default=[0.80, 0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20])
    ap.add_argument("--models", nargs="*", default=None)
    args = ap.parse_args()

    spec = DATASETS[args.dataset]
    cfg = load_config(spec["config"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(spec["manifest"])
    y_true = df["label_idx"].to_numpy()
    imgs = load_raw_images(df)
    print(f"{args.dataset}: {len(df)} test images, device={device}", flush=True)

    models = args.models or list(spec["models"])
    rows = []
    for name in models:
        ckpt = spec["models"].get(name)
        if not ckpt or not Path(ckpt).exists():
            print(f"  skip {name}: missing {ckpt}", flush=True)
            continue
        model = build_model(cfg, name=name).to(device)
        load_checkpoint(Path(ckpt), model, device=device)
        model.eval()
        # pass 1: identity predictions (reference for flip rate)
        base_pred = predict_at_scale(model, imgs, eval_transform(cfg, 1.0),
                                     device).argmax(1)
        for s in tqdm(args.scales, desc=f"{args.dataset}/{name}", unit="scale"):
            probs = predict_at_scale(model, imgs, eval_transform(cfg, s), device)
            pred = probs.argmax(1)
            acc = float((pred == y_true).mean())
            # macro F1
            f1s = []
            for c in np.unique(y_true):
                tp = int(((pred == c) & (y_true == c)).sum())
                fp = int(((pred == c) & (y_true != c)).sum())
                fn = int(((pred != c) & (y_true == c)).sum())
                f1s.append(2 * tp / (2 * tp + fp + fn + 1e-9))
            rows.append(dict(dataset=args.dataset, model=name,
                             atrous=name in spec["atrous"], scale=s,
                             accuracy=acc, f1_macro=float(np.mean(f1s)),
                             flip_rate=float((pred != base_pred).mean())))
        del model
        if device.type == "cuda":
            torch.cuda.empty_cache()

    res = pd.DataFrame(rows)
    csv_path = out_dir / f"scale_sensitivity_{args.dataset}.csv"
    res.to_csv(csv_path, index=False)
    print(f"Wrote {csv_path}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
        for name, g in res.groupby("model"):
            style = "-" if g["atrous"].iloc[0] else "--"
            axes[0].plot(g["scale"], g["accuracy"] * 100, style, label=name)
            axes[1].plot(g["scale"], g["flip_rate"] * 100, style, label=name)
        axes[0].set_title(f"{args.dataset}: accuracy vs input scale")
        axes[1].set_title(f"{args.dataset}: flip rate vs input scale")
        for ax in axes:
            ax.set_xlabel("input scale factor"); ax.legend(fontsize=7)
            ax.axvline(1.0, color="grey", lw=0.5)
            ax.grid(alpha=0.3)
        axes[0].set_ylabel("accuracy (%)"); axes[1].set_ylabel("flip rate (%)")
        fig.tight_layout()
        fig_path = out_dir / f"scale_sensitivity_{args.dataset}.png"
        fig.savefig(fig_path, dpi=150)
        print(f"Wrote {fig_path}")
    except Exception as e:
        print(f"figure skipped: {e}")


if __name__ == "__main__":
    main()
