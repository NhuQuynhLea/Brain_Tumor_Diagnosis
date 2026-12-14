# Paper Revision Package — JSTIC-2026-0006 Round 1

Everything needed for the major-revision response: all experiment outputs,
analyses, docs, and the scripts that generated them. Self-contained — this
folder can be zipped/moved as-is. Start with `SUMMARY.md`.

## Folder map

| Path | Contents | Reviewer point |
|---|---|---|
| `PROGRESS.md` | Timestamped run log of every task | — |
| `SUMMARY.md` | **Digested results of all experiments — read this first** | all |
| `R1_tau_sweep_val/` | τ sweep 0.60–0.90 on BraTS val (confirms τ=0.80 optimal; paper's 0.85 is a typo) | 3a |
| `R2_scale_sensitivity/` | Accuracy + flip-rate vs input scale 0.80–1.20, atrous vs non-atrous, BraTS + Nickparvar (CSV + PNG figures) | 3b, 3c |
| `R3_mcgtta_backbones/` | MCG-TTA vs base on all 12 BraTS backbones (metrics + subject metrics + timing JSONs) | 3c |
| `R4_near_duplicates/` | Nickparvar near-dup audit: 17% test↔train pairs, contact sheet PNG, de-duplicated metrics for 11 models × 3 seeds | 4a |
| `R5_statistics/` | Bootstrap CIs, TOST equivalence, McNemar, Wilson CIs on LGG recall | 2c, 4c |
| `R6_cpu_profiling/` | Honest CPU profile: i7-14700, 1-thread, 50wu/200timed, median+p95, RSS, env info. NOTE: `*_GPU.json` wall-clock TTA files here accidentally ran on CUDA; real 1-thread CPU wall-clock is in `R10_cpu_mcgtta_mem/cpu1t_*` | 1, 5 |
| `R7_existing_ablation/` | Stored ablation runs (conf/disagree/weakclass/subject + 5-view Full-TTA ceiling) — restore to the paper's Table IV | 5 |
| `R8_random_gating/` | Random-gating control, 10 reps at matched trigger rate (gate adds +1.16 pp F1) | 5 |
| `docs/` | Review form (.docx), reproduction report, pre-submission analysis notes | reference |
| `scripts/` | All scripts used, incl. the two runners (`run_revision.sh`, `run_revision_round2.sh`) | reproducibility |
| `logs/` | Full stdout/stderr per task | debugging |

## Re-run

```bash
bash paper_revision/scripts/run_revision.sh          # R1–R6
bash paper_revision/scripts/run_revision_round2.sh   # R3 extension + R8
```

Individual pieces (run from repo root):
```
.venv/Scripts/python.exe paper_revision/scripts/scale_sensitivity.py --dataset brats --out <outdir>
.venv/Scripts/python.exe paper_revision/scripts/near_duplicate_audit.py --out <outdir>
.venv/Scripts/python.exe paper_revision/scripts/paper_stats.py --out <outdir>
.venv/Scripts/python.exe paper_revision/scripts/cpu_profile.py --out <outdir> --threads 1
```

Note: the `random` TTA strategy was added to `scripts/evaluate_tta.py` /
`src/evaluation/tta.py` in the repo (`--tta mcgtta,random --random-reps 10`).

## Key revision takeaways (details in SUMMARY.md)

1. τ = 0.80 confirmed optimal on val; paper's "0.85" is a typo.
2. MCG-TTA slice-F1 gain generalizes to 9/12 backbones → general selective-TTA,
   not atrous-specific. Patient-level effect is mixed (report the trade-off).
3. Confidence gate beats random row selection +1.16 pp F1 at equal budget.
4. LS-Net vs ResNet-50 is *not* statistically equivalent (pooled Δ −0.86 pp,
   TOST fails) — replace "parity" language.
5. ~17% of Nickparvar test images are near-duplicates of train (mostly notumor);
   deduped LS-Net↔ResNet-50 gap ≈ 1.0 pp.
6. Real single-thread CPU profile on i7-14700: LS-Net 14.52 ms, 12.6× vs
   ResNet-50 — latency is machine-dependent; report protocol + CPU exactly.
7. LGG recall pooled 20/24 = 83.3% Wilson [64.1, 93.3] — wide CI, temper claims.
