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
[11:41:24] START R9a s456 eval custom_cnn
[11:41:40] DONE  R9a s456 eval custom_cnn (rc=0)
[11:41:40] START R9a s456 eval efficientnet_tiny
[11:41:49] DONE  R9a s456 eval efficientnet_tiny (rc=0)
[11:41:49] START R9a s456 eval efficientnetb0
[11:41:59] DONE  R9a s456 eval efficientnetb0 (rc=0)
[11:41:59] START R9a s456 eval lsnet
[11:42:08] DONE  R9a s456 eval lsnet (rc=0)
[11:42:08] START R9a s456 eval mobilenet_tiny
[11:42:16] DONE  R9a s456 eval mobilenet_tiny (rc=0)
[11:42:16] START R9a s456 eval mobilenetv2
[11:42:26] DONE  R9a s456 eval mobilenetv2 (rc=0)
[11:42:26] START R9a s456 eval mpac_resnet
[11:42:35] DONE  R9a s456 eval mpac_resnet (rc=0)
[11:42:35] START R9a s456 eval mpac_resnet_tiny
[11:42:44] DONE  R9a s456 eval mpac_resnet_tiny (rc=0)
[11:42:44] START R9a s456 eval resnet18
[11:42:53] DONE  R9a s456 eval resnet18 (rc=0)
[11:42:54] START R9a s456 eval resnet50
[11:43:05] DONE  R9a s456 eval resnet50 (rc=0)
[11:43:05] START R9a s456 eval resnet_tiny
[11:43:14] DONE  R9a s456 eval resnet_tiny (rc=0)
[11:43:14] START R9a s456 eval vgg16
[11:43:29] DONE  R9a s456 eval vgg16 (rc=0)
[11:43:29] START R9b lsnet mcgtta s456
[11:43:40] DONE  R9b lsnet mcgtta s456 (rc=0)
[11:43:40] START R9c table3
[11:43:41] DONE  R9c table3 (rc=0)
[11:43:41] START R9d patient bootstrap
[11:44:01] DONE  R9d patient bootstrap (rc=0)
[11:44:01] START R10 cpu mcgtta wallclock+rss
[11:44:13] DONE  R10 cpu mcgtta wallclock+rss (rc=0)
[11:44:13] ROUND3 COMPLETE

[11:45] ROUND3-FIX make_table3: lgg_caught derived from recall*support; md writer w/o tabulate
[11:46] ROUND3-FIX R10: real MCG-TTA wall-clock path added to run_tta_eval (probe+escalation);
        measured CPU mcgtta 4.99s total / 3.57 ms-per-slice vs full-TTA 14.34s / 10.24 ms
[11:46] ROUND3-FIX peak RSS for full eval pipeline: 1479 MB (mem_watch)

[15:41] R10-REDO: prior "CPU" timings were GPU — CUDA_VISIBLE_DEVICES="" did not
        hide device on Windows (log showed device: cuda). Files renamed *_GPU.
        New --device/--threads flags added to evaluate_tta.py; reran 3 rows at
        --device cpu --threads 1: none 28.3s (20.2ms/img), mcgtta 55.1s
        (39.3ms/img), full 164.7s (117.7ms/img); peak RSS 1.4-1.5GB.
        base_single 14.6-14.8ms matches R6 profiled 14.52ms -> consistent CPU.

[16:13] R11 s456 strategy ablation: vendored old multi-strategy code (commit
        52618af -> paper_revision/scripts/strats_s456/) and ran all 5 strategies
        on lsnet s456 checkpoint. Result: conf replicates MCG-TTA's s456 patient
        gain (F1 .8713, LGG 10/12) -> gain is gate-driven, not mechanism-driven.
        MCG-TTA edge = cost: 1394 vs 2150 extra forwards (35% fewer), same
        patient metrics. subject strategy got best patient F1 (.8998, 11/12).
