# Paper Revision — Experiment Runs (R1–R6)

Minimal run set agreed with the reviewer-response plan. Each task writes raw
outputs into its own folder here; `logs/` holds full stdout/stderr.

| Task | Reviewer point | Output folder |
|---|---|---|
| R4 Near-duplicate audit + dedup metrics | 4a | R4_near_duplicates/ |
| R5 Statistics (bootstrap CI, TOST, Wilson) | 2c, 4c | R5_statistics/ |
| R3 MCG-TTA on resnet_tiny, resnet50, mpac_resnet_tiny (BraTS s42) | 3c | R3_mcgtta_backbones/ |
| R1 tau sweep 0.60–0.90 on BraTS val split | 3a/τ justification | R1_tau_sweep_val/ |
| R2 Scale-sensitivity curves (atrous vs non-atrous, BraTS + Nickparvar) | 3b, 3c | R2_scale_sensitivity/ |
| R6 Honest CPU profiling (1-thread, 50 warm/200 timed, RSS, wall-clock TTA) | 1, 5 | R6_cpu_profiling/ |

## Progress log
[2026-12-13 22:56:50] ================ REVISION RUN START ================
[2026-12-13 22:56:50] START  R4 near-duplicate audit
[2026-12-13 22:56:59] DONE   R4 near-duplicate audit
[2026-12-13 22:56:59] START  R5 statistics (bootstrap/TOST/Wilson)
[2026-12-13 22:57:01] FAIL   R5 statistics (bootstrap/TOST/Wilson) -> see paper_revision/logs/r5_stats.log
[2026-12-13 22:57:01] START  R3 MCG-TTA on resnet_tiny (BraTS s42)
[2026-12-13 22:57:13] DONE   R3 MCG-TTA on resnet_tiny (BraTS s42)
[2026-12-13 22:57:13] COPIED results/runs/20261213_225707_tta_rev_resnet_tiny -> R3_mcgtta_backbones/resnet_tiny
[2026-12-13 22:57:13] START  R3 MCG-TTA on resnet50 (BraTS s42)
[2026-12-13 22:57:26] DONE   R3 MCG-TTA on resnet50 (BraTS s42)
[2026-12-13 22:57:26] COPIED results/runs/20261213_225717_tta_rev_resnet50 -> R3_mcgtta_backbones/resnet50
[2026-12-13 22:57:26] START  R3 MCG-TTA on mpac_resnet_tiny (BraTS s42)
[2026-12-13 22:57:38] DONE   R3 MCG-TTA on mpac_resnet_tiny (BraTS s42)
[2026-12-13 22:57:38] COPIED results/runs/20261213_225730_tta_rev_mpac_resnet_tiny -> R3_mcgtta_backbones/mpac_resnet_tiny
[2026-12-13 22:57:38] START  R1 tau sweep on BraTS val
[2026-12-13 22:57:57] DONE   R1 tau sweep on BraTS val
[2026-12-13 22:57:58] COPIED results/runs/20261213_225743_tta_rev_tau_sweep_val summary -> R1_tau_sweep_val/
[2026-12-13 22:57:58] START  R2 scale sensitivity BraTS
[22:58:02] R5 statistics RE-RUN DONE
[2026-12-13 22:58:15] DONE   R5 statistics (re-run after column fix) -> R5_statistics/
[2026-12-13 23:00:37] DONE   R2 scale sensitivity BraTS
[2026-12-13 23:00:37] START  R2 scale sensitivity Nickparvar
[2026-12-13 23:02:46] DONE   R2 scale sensitivity Nickparvar
[2026-12-13 23:02:46] START  R6a CPU profile 1-thread
[2026-12-13 23:07:28] DONE   R6a CPU profile 1-thread
[2026-12-13 23:07:28] START  R6b CPU wall-clock base inference (none)
[2026-12-13 23:07:36] DONE   R6b CPU wall-clock base inference (none)
[2026-12-13 23:07:36] START  R6c CPU wall-clock full TTA 6-view
[2026-12-13 23:07:56] DONE   R6c CPU wall-clock full TTA 6-view
[2026-12-13 23:07:56] ================ REVISION RUN COMPLETE ================
[2026-12-13 23:13:08] DONE   R2 scale sensitivity RE-RUN (flip-rate fix) -> R2_scale_sensitivity/
[2026-12-13 23:13:56] ALL TASKS COMPLETE - see SUMMARY.md
[2026-12-13 23:26:27] ================ ROUND 2 START ================
[2026-12-13 23:26:27] START  R3 MCG-TTA on efficientnet_tiny (BraTS s42)
[2026-12-13 23:26:39] DONE   R3 MCG-TTA on efficientnet_tiny (BraTS s42)
[2026-12-13 23:26:39] COPIED results/runs/20261213_232631_tta_rev_efficientnet_tiny -> R3_mcgtta_backbones/efficientnet_tiny
[2026-12-13 23:26:39] START  R3 MCG-TTA on mobilenet_tiny (BraTS s42)
[2026-12-13 23:26:56] DONE   R3 MCG-TTA on mobilenet_tiny (BraTS s42)
[2026-12-13 23:26:56] COPIED results/runs/20261213_232643_tta_rev_mobilenet_tiny -> R3_mcgtta_backbones/mobilenet_tiny
[2026-12-13 23:26:56] START  R3 MCG-TTA on mpac_resnet (BraTS s42)
[2026-12-13 23:27:05] DONE   R3 MCG-TTA on mpac_resnet (BraTS s42)
[2026-12-13 23:27:05] COPIED results/runs/20261213_232700_tta_rev_mpac_resnet -> R3_mcgtta_backbones/mpac_resnet
[2026-12-13 23:27:05] START  R3 MCG-TTA on resnet18 (BraTS s42)
[2026-12-13 23:27:16] DONE   R3 MCG-TTA on resnet18 (BraTS s42)
[2026-12-13 23:27:16] COPIED results/runs/20261213_232709_tta_rev_resnet18 -> R3_mcgtta_backbones/resnet18
[2026-12-13 23:27:16] START  R3 MCG-TTA on vgg16 (BraTS s42)
[2026-12-13 23:27:36] DONE   R3 MCG-TTA on vgg16 (BraTS s42)
[2026-12-13 23:27:36] COPIED results/runs/20261213_232720_tta_rev_vgg16 -> R3_mcgtta_backbones/vgg16
[2026-12-13 23:27:36] START  R3 MCG-TTA on efficientnetb0 (BraTS s42)
[2026-12-13 23:27:46] DONE   R3 MCG-TTA on efficientnetb0 (BraTS s42)
[2026-12-13 23:27:46] COPIED results/runs/20261213_232740_tta_rev_efficientnetb0 -> R3_mcgtta_backbones/efficientnetb0
[2026-12-13 23:27:46] START  R3 MCG-TTA on mobilenetv2 (BraTS s42)
[2026-12-13 23:27:56] DONE   R3 MCG-TTA on mobilenetv2 (BraTS s42)
[2026-12-13 23:27:56] COPIED results/runs/20261213_232750_tta_rev_mobilenetv2 -> R3_mcgtta_backbones/mobilenetv2
[2026-12-13 23:27:56] START  R3 MCG-TTA on custom_cnn (BraTS s42)
[2026-12-13 23:28:06] DONE   R3 MCG-TTA on custom_cnn (BraTS s42)
[2026-12-13 23:28:06] COPIED results/runs/20261213_232800_tta_rev_custom_cnn -> R3_mcgtta_backbones/custom_cnn
[2026-12-13 23:28:06] START  R3 MCG-TTA on custom_cnn_tiny (BraTS s42)
[2026-12-13 23:28:16] DONE   R3 MCG-TTA on custom_cnn_tiny (BraTS s42)
[2026-12-13 23:28:16] COPIED results/runs/20261213_232810_tta_rev_custom_cnn_tiny -> R3_mcgtta_backbones/custom_cnn_tiny
[2026-12-13 23:28:16] START  R8 random-gating control (10 reps, LS-Net BraTS s42)
[2026-12-13 23:28:35] DONE   R8 random-gating control (10 reps, LS-Net BraTS s42)
[2026-12-13 23:28:35] COPIED results/runs/20261213_232820_tta_rev_randomgate -> R8_random_gating/
[2026-12-13 23:28:35] ================ ROUND 2 COMPLETE ================
