#!/usr/bin/env bash
# Master runner for paper-revision experiments R1-R6 (minimal set).
# Sequential execution: GPU evals first, CPU profiling last (clean timings).
# Progress is appended to paper_revision/PROGRESS.md; per-task stdout/stderr
# goes to paper_revision/logs/<task>.log
set -uo pipefail
cd "$(dirname "$0")/../.."

PY=.venv/Scripts/python.exe
REV=paper_revision
PROG=$REV/PROGRESS.md
BRATS_S42=results/runs/20261007_221751_run_all_brats_ft_s42

note(){ echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$PROG"; }

run(){
  local name="$1" log="$REV/logs/$2.log"; shift 2
  note "START  $name"
  if "$@" > "$log" 2>&1; then
    note "DONE   $name"
  else
    note "FAIL   $name -> see $log"
  fi
}

note "================ REVISION RUN START ================"

# ---------- R4: near-duplicate audit + dedup metrics (CPU, fast) ----------
run "R4 near-duplicate audit" r4_dedup \
  $PY paper_revision/scripts/near_duplicate_audit.py --out $REV/R4_near_duplicates

# ---------- R5: statistics package (CPU, fast) ----------
run "R5 statistics (bootstrap/TOST/Wilson)" r5_stats \
  $PY paper_revision/scripts/paper_stats.py --out $REV/R5_statistics

# ---------- R3: MCG-TTA on other backbones, BraTS s42 ----------
for m in resnet_tiny resnet50 mpac_resnet_tiny; do
  run "R3 MCG-TTA on $m (BraTS s42)" "r3_mcgtta_$m" \
    $PY scripts/evaluate_tta.py --config configs/config_brats.yaml --model $m \
      --checkpoint $BRATS_S42/models/$m/best.pt \
      --tta mcgtta,none --tau 0.80 --tta-views 6 --name rev_$m
  d=$(ls -dt results/runs/*_tta_rev_$m 2>/dev/null | head -1)
  if [ -n "$d" ]; then
    mkdir -p "$REV/R3_mcgtta_backbones/$m"
    cp "$d"/metrics/*_metrics.json "$d"/metrics/*_subject_metrics.json \
       "$d"/metrics/*_timing.json "$REV/R3_mcgtta_backbones/$m/" 2>/dev/null
    note "COPIED $d -> R3_mcgtta_backbones/$m"
  fi
done

# ---------- R1: tau sweep on validation split ----------
run "R1 tau sweep on BraTS val" r1_tau_sweep \
  $PY scripts/evaluate_tta.py --config configs/config_brats.yaml --model lsnet \
    --checkpoint $BRATS_S42/models/lsnet/best.pt \
    --split val --tta mcgtta,none,full --tta-views 6 \
    --tau-sweep 0.60 0.70 0.75 0.80 0.85 0.90 --name rev_tau_sweep_val
d=$(ls -dt results/runs/*_tta_rev_tau_sweep_val 2>/dev/null | head -1)
if [ -n "$d" ]; then
  cp "$d"/metrics/tta_strategies_summary.csv "$REV/R1_tau_sweep_val/" 2>/dev/null
  note "COPIED $d summary -> R1_tau_sweep_val/"
fi

# ---------- R2: scale-sensitivity curves ----------
run "R2 scale sensitivity BraTS" r2_scale_brats \
  $PY paper_revision/scripts/scale_sensitivity.py \
    --dataset brats --out $REV/R2_scale_sensitivity

run "R2 scale sensitivity Nickparvar" r2_scale_nickparvar \
  $PY paper_revision/scripts/scale_sensitivity.py \
    --dataset nickparvar --out $REV/R2_scale_sensitivity

# ---------- R6: honest CPU profiling (runs last; keep machine idle) ----------
run "R6a CPU profile 1-thread" r6_cpu_profile_1t \
  env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  $PY paper_revision/scripts/cpu_profile.py \
    --out $REV/R6_cpu_profiling --threads 1

run "R6b CPU wall-clock base inference (none)" r6_cpu_base \
  env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  $PY scripts/evaluate_tta.py --config configs/config_brats.yaml --model lsnet \
    --checkpoint $BRATS_S42/models/lsnet/best.pt \
    --tta none --name rev_cpu_base
d=$(ls -dt results/runs/*_tta_rev_cpu_base 2>/dev/null | head -1)
[ -n "$d" ] && cp "$d"/metrics/*_timing.json "$REV/R6_cpu_profiling/cpu_base_timing.json" 2>/dev/null

run "R6c CPU wall-clock full TTA 6-view" r6_cpu_fulltta \
  env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  $PY scripts/evaluate_tta.py --config configs/config_brats.yaml --model lsnet \
    --checkpoint $BRATS_S42/models/lsnet/best.pt \
    --tta full --tta-views 6 --name rev_cpu_fulltta
d=$(ls -dt results/runs/*_tta_rev_cpu_fulltta 2>/dev/null | head -1)
[ -n "$d" ] && cp "$d"/metrics/*_timing.json "$REV/R6_cpu_profiling/cpu_fulltta_timing.json" 2>/dev/null

note "================ REVISION RUN COMPLETE ================"
