#!/usr/bin/env bash
# Round 2: R3 extension (all remaining BraTS backbones) + R8 random-gating.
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
  if "$@" > "$log" 2>&1; then note "DONE   $name";
  else note "FAIL   $name -> see $log"; fi
}

note "================ ROUND 2 START ================"

# ---------- R3 ext: MCG-TTA on remaining BraTS backbones (s42) ----------
for m in efficientnet_tiny mobilenet_tiny mpac_resnet resnet18 vgg16 \
         efficientnetb0 mobilenetv2 custom_cnn custom_cnn_tiny; do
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

# ---------- R8: random-gating control on LS-Net (BraTS s42) ----------
mkdir -p "$REV/R8_random_gating"
run "R8 random-gating control (10 reps, LS-Net BraTS s42)" r8_random_gate \
  $PY scripts/evaluate_tta.py --config configs/config_brats.yaml --model lsnet \
    --checkpoint $BRATS_S42/models/lsnet/best.pt \
    --tta mcgtta,random --tau 0.80 --tta-views 6 --random-reps 10 \
    --name rev_randomgate
d=$(ls -dt results/runs/*_tta_rev_randomgate 2>/dev/null | head -1)
if [ -n "$d" ]; then
  cp "$d"/metrics/tta_strategies_summary.csv "$REV/R8_random_gating/" 2>/dev/null
  cp "$d"/metrics/*_metrics.json "$d"/metrics/*_subject_metrics.json \
     "$REV/R8_random_gating/" 2>/dev/null
  note "COPIED $d -> R8_random_gating/"
fi

note "================ ROUND 2 COMPLETE ================"
