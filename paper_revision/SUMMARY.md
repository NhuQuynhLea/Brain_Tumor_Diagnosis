# Revision Experiments — Results Summary (R1–R6)

Generated 2026-12-13. All outputs reproducible via `paper_revision/scripts/`.
Raw per-task logs in `logs/`; progress in `PROGRESS.md`.

## R4 — Near-duplicate audit, Nickparvar (reviewer 4a)

dHash-256, test→train nearest neighbour:
- **179/1052 test images (17.0%) have a near-duplicate in train at Hamming ≤5**;
  64 (6.1%) exact duplicates; 205 (19.5%) within ≤10.
- Flagged images are mostly **notumor** (149/179).
- De-duplicated test set: 873 images. Accuracy (3-seed mean):

| Model | all | dedup |
|---|---|---|
| LS-Net | 98.29 | 97.97 |
| ResNet-50 | 99.14 | 99.01 |

Gap LS-Net↔ResNet-50 widens 0.85 → ~1.0 pp after dedup. Files: `dedup_metrics.csv`
(all 11 models × 3 seeds), `near_dup_pairs.csv`, `near_dup_contact_sheet.png`
(visual check), `audit_summary.json`, `hash_cache.npz`.

## R5 — Statistics (reviewer 2c, 4c)

- **LS-Net vs ResNet-50 (paired, pooled 3×1052): Δacc = −0.86 pp [−1.24, −0.51]**.
  McNemar p = 0.0009 / 0.027 / 0.182 (seeds 42/123/456). TOST at ±1 pp:
  equivalence **not** established — LS-Net is significantly worse on 2/3 seeds.
  Note: paper's reported McNemar values (p=0.109/0.078/0.125) do not match these
  recomputed values — needs correction or explanation in revision.
- **MCG-TTA vs base (slice F1):** s42 +1.83 pp [+0.33, +3.37] (significant);
  s123 +1.04 [−0.89, +3.10] (not significant).
- **Patient level:** s42 Δ = 0; s123 Δacc −1.79 pp, ΔF1 −2.37 pp — the
  patient-level trade-off is real and must be stated.
- **LGG recall Wilson CIs:** pooled 20/24 = 83.3% [64.1, 93.3] — very wide, as
  the reviewer warned.

Full details: `R5_statistics/stats_report.md`, `stats_summary.csv`.

## R3 — MCG-TTA on other backbones, BraTS test s42 (reviewer 3c)

All 12 trained backbones (τ=0.80, 6 views):

| Model | Slice F1 base→mcgtta | Patient F1 base→mcgtta | Patient Acc | LGG recall |
|---|---|---|---|---|
| custom_cnn | 79.42 → 81.15 (+1.73) | 81.74 → 81.74 | 89.29 → 89.29 | 7/12 → 7/12 |
| custom_cnn_tiny | 83.84 → 84.65 (+0.81) | 87.13 → 89.98 (+2.85) | 91.07 → 92.86 | 10/12 → 11/12 |
| efficientnet_tiny | 76.72 → 79.49 (+2.77) | 84.39 → 84.39 | 87.50 → 87.50 | 12/12 → 12/12 |
| efficientnetb0 | 83.76 → 85.03 (+1.27) | 92.28 → 92.28 | 94.64 → 94.64 | 11/12 → 11/12 |
| mobilenet_tiny | 65.10 → 63.57 (−1.53) | 67.78 → 63.16 (−4.62) | 73.21 → 67.86 | 9/12 → 9/12 |
| mobilenetv2 | 78.06 → 80.27 (+2.21) | 76.83 → 76.83 | 83.93 → 83.93 | 8/12 → 8/12 |
| mpac_resnet | 83.87 → 84.86 (+0.99) | 84.09 → 87.13 (+3.04) | 89.29 → 91.07 | 9/12 → 10/12 |
| mpac_resnet_tiny | 77.89 → 78.94 (+1.05) | 84.09 → 79.96 (−4.13) | 89.29 → 85.71 | 9/12 → 9/12 |
| resnet18 | 80.34 → 80.16 (−0.18) | 79.96 → 79.96 | 85.71 → 85.71 | 9/12 → 9/12 |
| resnet50 | 85.37 → 86.16 (+0.79) | 88.69 → 85.35 (−3.34) | 92.86 → 91.07 | 9/12 → 8/12 |
| resnet_tiny | 82.51 → 84.43 (+1.92) | 83.03 → 83.03 | 89.29 → 89.29 | 8/12 → 8/12 |
| vgg16 | 89.35 → 88.78 (−0.57) | 89.98 → 92.28 (+2.30) | 92.86 → 94.64 | 11/12 → 11/12 |
| **lsnet** | 83.69 → 85.52 (+1.83) | 89.98 → 89.98 | 92.86 → 92.86 | 11/12 → 11/12 |

Takeaway: slice-F1 improves for 9/12 backbones — the benefit is **not
atrous-specific** (reframe MCG-TTA as a general selective-TTA policy).
Patient-level effects are mixed (+ for custom_cnn_tiny/mpac_resnet/vgg16,
− for mobilenet_tiny/mpac_resnet_tiny/resnet50, neutral elsewhere) — the
trade-off must be stated, not hidden.

## R8 — Random-gating control (reviewer 5)

LS-Net BraTS s42, identical 31.9% trigger rate, same scale-probe + escalation
pipeline; 10 seeded random subsets:

| Policy | Slice F1 | Slice Acc | Patient F1 | n_escalated | modelled ms |
|---|---|---|---|---|---|
| Confidence gate (MCG-TTA) | **85.52** | 89.86 | 89.98 | 168 | 3.84 |
| Random gate (10 reps) | 84.36 ± 0.30 | 89.24 ± 0.20 | 89.98 | ~65 | ~3.40 |
| Base (no TTA) | 83.69 | 89.29 | 89.98 | 0 | 1.90 |

The confidence gate contributes **+1.16 pp slice F1 over random row selection
at the same budget** — it selects genuinely ambiguous inputs (random rows
escalate ~2.5× less often). Random gating still gains over base (TTA itself
helps), so the honest claim is: the gate adds value on top of generic TTA,
and MCG-TTA ≈ confidence-gated full TTA in accuracy at ~20% lower cost.

## R1 — τ sweep on BraTS val (1400→1369 slices)

| τ | trigger | val F1 | modelled ms |
|---|---|---|---|
| base | — | 87.97 | 1.90 |
| 0.60 | 7.1% | 90.15 | 2.65 |
| 0.70 | 13.7% | 91.02 | 3.17 |
| 0.75 | 19.0% | 91.26 | 3.49 |
| **0.80** | **27.3%** | **91.38** | **3.94** |
| 0.85 | 61.2% | 91.28 | 5.41 |
| 0.90 | 87.6% | 91.06 | 6.53 |

τ = 0.80 is the val-optimal operating point → justifies the value used in all
test runs, and confirms the paper's stated τ = 0.85 is a typo (would trigger
~50–61%, not 27.6%).

## R2 — Scale-sensitivity curves (reviewer 3b/3c)

Accuracy drop from s=1.0 and flip rate at extreme scales (see
`scale_sensitivity_{brats,nickparvar}.csv/.png`):

- **BraTS:** atrous models are mid-pack — LS-Net max drop 3.8 pp,
  MPAC-ResNet-Tiny 4.3 pp vs EfficientNet-Tiny 10.4, MobileNet-Tiny 24.8;
  ResNet-Tiny (2.2) and ResNet-50 (2.3) are the *most* stable.
- **Nickparvar:** LS-Net is the least stable compact at scale-down
  (16.3% flips @0.80) but MPAC-ResNet-Tiny (also atrous) is stable (8.7%);
  ResNet-50 most stable (1.2%).

Interpretation: scale sensitivity is a property of *compact* models broadly,
not specifically of atrous sampling → revise the mechanism story to
"uncertainty-gated probing within the training augmentation envelope".

## R6 — Honest CPU profiling (reviewer 1, 5)

Platform: **Intel Core i7-14700**, Windows 11, torch 2.14.0+cu126, Python 3.13,
`torch.set_num_threads(1)`, 50 warm-up + 200 timed runs, batch 1.

| Model | fp32 MB | GFLOPs | median ms | p95 ms | speedup vs R50 |
|---|---|---|---|---|---|
| VGG-16 | 105.14 | 30.72 | 593.84 | 598.05 | 0.31× |
| ResNet-50 | 89.71 | 8.17 | 182.93 | 186.42 | 1.00× |
| ResNet-18 | 42.64 | 3.63 | 86.52 | 88.78 | 2.11× |
| EfficientNet-B0 | 15.31 | 0.77 | 38.41 | 39.10 | 4.76× |
| MobileNet-V2 | 8.50 | 0.60 | 22.29 | 22.75 | 8.21× |
| MPAC-ResNet | 7.10 | 2.17 | 55.28 | 55.68 | 3.31× |
| ResNet-Tiny | 3.72 | 2.51 | 49.19 | 49.77 | 3.72× |
| **LS-Net** | **3.49** | **0.36** | **14.52** | **14.87** | **12.60×** |
| EfficientNet-Tiny | 2.88 | 0.19 | 17.48 | 17.82 | 10.46× |
| MPAC-ResNet-Tiny | 2.74 | 0.92 | 28.70 | 29.24 | 6.38× |
| MobileNet-Tiny | 1.53 | 0.12 | 8.91 | 9.21 | 20.53× |

Wall-clock batched eval (batch 32, default threads, CPU): base pipeline
2.0 ms/slice effective; unconditional 6-view TTA 10.24 ms/slice effective —
use as "pipeline throughput" numbers, distinct from single-slice latency.

Caveat for the paper: latency is machine-dependent — this CPU gives a *larger*
speedup (12.6×) than the submitted 6.01×. Report the protocol + CPU model
exactly.

## Status: all 6 tasks complete

## R9 — BraTS seed-456 + full 3-seed Table III (round 3)

**Split counts confirmed against manifests** (correct the draft):
train = 257 subjects (204 HGG / 53 LGG), val = 55 (44/11), test = 56 (44/12).

**Full 3-seed Table III** (`R9_s456_table3/table3_3seed.csv`): all models x
seeds 42/123/456 (custom_cnn_tiny has no s456 checkpoint -> n=2). Top by
slice F1: vgg16 .8808+-.0214, resnet50 .8505+-.0078, lsnet .8185+-.0170.
LS-Net patient F1 3-seed: .8723+-.0370; LGG pooled 28/36 = .778.

**Patient-level bootstrap (10k resamples, LS-Net base vs MCG-TTA):**
- s42: identical (acc .9286, F1 .8998, LGG 11/12 both)
- s123: MCG-TTA lower — acc -.0179 [-.054,0], F1 -.0237 [-.082,0]
- s456: MCG-TTA higher — acc +.0179 [-.036,+.071], F1 +.0410 [-.049,+.155]
- Pooled patient F1: base .8723 vs MCG-TTA .8781 -> patient-level effect is
  seed-dependent and nets ~neutral, NOT a consistent cost.

## R10 — real CPU MCG-TTA wall-clock + peak memory (i7-14700, 1 thread)

CORRECTED (round 3b): the first "CPU" timings actually ran on CUDA —
CUDA_VISIBLE_DEVICES="" did not hide the GPU on Windows (log showed
device: cuda). New --device/--threads flags added to evaluate_tta.py;
reran with --device cpu --threads 1. Old files kept as *_GPU.json in
R6_cpu_profiling/ and R10_cpu_mcgtta_mem/.

New real timed path in run_tta_eval (probe pass on gated rows + escalation
pass on disagreements) — matches replay-path metrics exactly (F1 .8561,
trigger 31.9%), validating the implementation.

| pipeline (1-thread CPU, 1400 img) | total_s | ms/slice | peak RSS |
|---|---|---|---|
| base (none)   | 28.3   | 20.2   | 1.42 GB |
| MCG-TTA real  | 55.1   | 39.3   | 1.47 GB |
| full-TTA      | 164.7  | 117.7  | 1.44 GB |

MCG-TTA = **2.99x measured speedup over full TTA** (tta_s 27.1 vs 136.7 s);
1.94x over base, matching the modelled 1.92x. Single-image latency
14.6-14.8 ms inside these runs confirms the R6 profiled 14.52 ms.

## R11 — s456 full strategy ablation (completes 3-seed Table IV)

Recovered the old multi-strategy code (vendored at commit 52618af) and ran
conf/subject/weakclass/disagree/scalempac on LS-Net BraTS s456:

| strategy | trig% | slice F1 | patient F1 | LGG | extra fwd | modelled ms |
|---|---|---|---|---|---|---|
| conf      | 30.7 | 85.02 | 87.13 | 10/12 | 2150 | 11.76 |
| subject   | 35.7 | 84.50 | **89.98** | **11/12** | 2500 | 12.92 |
| weakclass | 43.0 | 85.02 | 87.13 | 10/12 | 3010 | 14.61 |
| disagree  | 30.7 | 84.14 | 87.13 | 10/12 | 890  | 7.59  |
| scalempac | 30.7 | 84.85 | 87.13 | 10/12 | 1394 | 9.26  |

**Verdict:** the s456 patient-level gain is GATE-driven, not mechanism-driven —
simple `conf` reproduces MCG-TTA's patient F1 (.8713) and LGG (10/12) exactly.
MCG-TTA's defensible edge is efficiency: 1394 vs 2150 extra forwards (-35%) at
equal-or-better slice F1 vs conf on 2/3 seeds. Supports the honest claim:
"MCG-TTA ~= confidence-gated full TTA in accuracy at ~20-35% lower compute."
