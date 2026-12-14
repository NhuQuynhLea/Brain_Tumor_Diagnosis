#!/usr/bin/env bash
# Round 3: fill remaining gaps — s456 evals, LS-Net MCG-TTA s456,
# CPU MCG-TTA wall-clock + peak RSS, 3-seed Table III, patient bootstrap.
set -uo pipefail
cd "$(dirname "$0")/../.."
REV=paper_revision
LOG=$REV/logs
PY=.venv/Scripts/python.exe
S456=results/runs/20261009_033959_run_all_brats_ft_s456
S42=results/runs/20261007_221751_run_all_brats_ft_s42
S123=results/runs/20261008_154220_run_all_brats_ft_s123

run() {
  local name="$1" log="$2"; shift 2
  echo "[$(date '+%H:%M:%S')] START $name" | tee -a $REV/PROGRESS.md
  "$@" > "$LOG/$log.log" 2>&1
  echo "[$(date '+%H:%M:%S')] DONE  $name (rc=$?)" | tee -a $REV/PROGRESS.md
}

mkdir -p $LOG $REV/R9_s456_table3 $REV/R10_cpu_mcgtta_mem

# --- R9a: evaluate all s456 checkpoints (by-subject) ---
for ck in "$S456"/models/*/best.pt; do
  m=$(basename "$(dirname "$ck")")
  run "R9a s456 eval $m" "r9_s456_$m" \
    $PY scripts/evaluate.py --config configs/config_brats.yaml \
      --run "$S456" --model "$m" --checkpoint "$ck" \
      --by-subject --skip-gradcam
done

# --- R9b: LS-Net MCG-TTA + base on s456 ---
run "R9b lsnet mcgtta s456" r9_lsnet_s456_tta \
  $PY scripts/evaluate_tta.py --config configs/config_brats.yaml \
    --model lsnet --checkpoint "$S456/models/lsnet/best.pt" \
    --tta mcgtta,none --tau 0.80 --tta-views 6 --name rev_lsnet_s456

# --- R9c: 3-seed Table III ---
run "R9c table3" r9_table3 \
  $PY paper_revision/scripts/make_table3.py \
    --s42 "$S42" --s123 "$S123" --s456 "$S456" \
    --out $REV/R9_s456_table3

# --- R9d: patient-level bootstrap CI (LS-Net base vs MCG-TTA, 3 seeds) ---
TTA456=$(ls -dt results/runs/*_tta_rev_lsnet_s456 2>/dev/null | head -1)
run "R9d patient bootstrap" r9_patient_boot \
  $PY paper_revision/scripts/brats_patient_stats.py \
    --out $REV/R9_s456_table3 \
    --spec "{
      \"s42\": {\"base\": \"$S42/metrics/lsnet_predictions.csv\",
                \"tta\": \"results/runs/20261011_172742_tta_lsnet_strats_s42/metrics/lsnet_scalempac6_t80_predictions.csv\"},
      \"s123\": {\"base\": \"$S123/metrics/lsnet_predictions.csv\",
                 \"tta\": \"results/runs/20261011_172956_tta_lsnet_strats_s123/metrics/lsnet_scalempac6_t80_predictions.csv\"},
      \"s456\": {\"base\": \"$S456/metrics/lsnet_predictions.csv\",
                 \"tta\": \"$TTA456/metrics/lsnet_mcgtta6_t80_predictions.csv\"}
    }"

# --- R10: CPU MCG-TTA wall-clock + peak RSS ---
run "R10 cpu mcgtta wallclock+rss" r10_cpu_mcgtta \
  env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  $PY paper_revision/scripts/mem_watch.py \
    --out $REV/R10_cpu_mcgtta_mem/peak_rss.json -- \
    $PY scripts/evaluate_tta.py --config configs/config_brats.yaml \
      --model lsnet --checkpoint "$S42/models/lsnet/best.pt" \
      --tta mcgtta --tau 0.80 --tta-views 6 --name rev_cpu_mcgtta
d=$(ls -dt results/runs/*_tta_rev_cpu_mcgtta 2>/dev/null | head -1)
[ -n "$d" ] && cp "$d"/metrics/*_timing.json "$REV/R10_cpu_mcgtta_mem/" 2>/dev/null

echo "[$(date '+%H:%M:%S')] ROUND3 COMPLETE" | tee -a $REV/PROGRESS.md
