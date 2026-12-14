"""R6a — Honest CPU edge profiling (reviewer 1, 5).

Pins inference to CPU with torch.set_num_threads() and reports per-model
median + p95 single-image latency (50 warm-up, 200 timed runs), peak RSS
memory, and exact environment info. Output replaces the paper's current
latency column, which was measured under an undocumented protocol.

    .venv/Scripts/python.exe paper_revision/scripts/cpu_profile.py \
        --out paper_revision/R6_cpu_profiling --threads 1
"""

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import pandas as pd
import torch

from src.evaluation.complexity import measure_flops, model_size_mb
from src.models.model_factory import available_models, build_model, count_parameters
from src.utils.config import load_config

MODELS = ["vgg16", "resnet50", "resnet18", "efficientnetb0", "mobilenetv2",
          "mpac_resnet", "resnet_tiny", "lsnet", "efficientnet_tiny",
          "mpac_resnet_tiny", "mobilenet_tiny"]


def env_info():
    info = dict(
        cpu=platform.processor() or "unknown",
        machine=platform.machine(),
        os=f"{platform.system()} {platform.release()} ({platform.version()})",
        python=platform.python_version(),
        torch=torch.__version__,
        omp_threads=os.environ.get("OMP_NUM_THREADS", "unset"),
        mkl_threads=os.environ.get("MKL_NUM_THREADS", "unset"),
    )
    try:
        import psutil
        info["ram_gb"] = round(psutil.virtual_memory().total / 1e9, 1)
    except Exception:
        pass
    try:
        info["openmp_threads_max"] = torch.get_num_threads()
    except Exception:
        pass
    return info


def profile(model, device, shape, n_warmup, n_runs):
    import psutil
    proc = psutil.Process()
    model = model.to(device).eval()
    x = torch.randn(shape, device=device)
    rss0 = proc.memory_info().rss
    peak = rss0
    with torch.no_grad():
        for _ in range(n_warmup):
            model(x)
            peak = max(peak, proc.memory_info().rss)
        times = []
        for _ in range(n_runs):
            t0 = time.perf_counter()
            model(x)
            times.append((time.perf_counter() - t0) * 1000)
            peak = max(peak, proc.memory_info().rss)
    t = sorted(times)
    return dict(median_ms=t[len(t) // 2], p95_ms=t[int(len(t) * 0.95)],
                min_ms=t[0], peak_rss_mb=(peak - rss0) / 1e6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--n-warmup", type=int, default=50)
    ap.add_argument("--n-runs", type=int, default=200)
    ap.add_argument("--models", nargs="*", default=MODELS)
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(args.threads)
    device = torch.device("cpu")
    cfg = load_config()
    shape = (1, 3, cfg.data.image_size, cfg.data.image_size)
    info = env_info()
    print(json.dumps(info, indent=2), flush=True)

    rows = []
    for name in args.models:
        model = build_model(cfg, name=name)
        counts = count_parameters(model)
        r = profile(model, device, shape, args.n_warmup, args.n_runs)
        rows.append(dict(model=name, threads=args.threads,
                         params=counts["total"],
                         fp32_mb=model_size_mb(model),
                         gflops=measure_flops(model, shape, device) / 1e9,
                         **r))
        print(f"{name:20s} median={r['median_ms']:.2f}ms p95={r['p95_ms']:.2f}ms "
              f"peakRSS={r['peak_rss_mb']:.0f}MB", flush=True)
        del model

    df = pd.DataFrame(rows)
    tag = f"{args.threads}t"
    df.to_csv(out_dir / f"cpu_profile_{tag}.csv", index=False)
    with open(out_dir / f"env_info_{tag}.json", "w") as f:
        json.dump(info, f, indent=2)
    print(f"Wrote {out_dir}")


if __name__ == "__main__":
    main()
