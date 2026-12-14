# Statistics report

## A. Nickparvar: LS-Net vs ResNet-50 (paired, test N=1052)

- seed 42: Δacc = -1.236 pp 95%CI [-1.904, -0.570], McNemar p=0.0009, TOST equiv @1pp: False
- seed 123: Δacc = -0.856 pp 95%CI [-1.521, -0.190], McNemar p=0.0265, TOST equiv @1pp: False
- seed 456: Δacc = -0.475 pp 95%CI [-1.046, +0.095], McNemar p=0.1824, TOST equiv @1pp: False
- pooled (3x1052): Δacc = -0.856 pp 95%CI [-1.236, -0.507]

## B. BraTS slice level: LS-Net base vs MCG-TTA

- seed 42: Δacc +1.00 pp [-0.07,+2.14], ΔF1 +1.83 pp [+0.33,+3.37], McNemar p=0.0933
- seed 123: Δacc +0.14 pp [-1.14,+1.43], ΔF1 +1.04 pp [-0.89,+3.10], McNemar p=0.9141

## C. BraTS patient level (subject bootstrap, 2000x)

- seed 42 acc_base: 92.86% [85.71,98.21]
- seed 42 acc_mcgtta: 92.86% [85.71,98.21]
- seed 42 f1_base: 89.98% [78.79,97.77]
- seed 42 f1_mcgtta: 89.98% [78.79,97.77]
- seed 42 Δ(mcgtta-base): acc +0.00 pp, F1 +0.00 pp
- seed 123 acc_base: 92.86% [85.71,98.21]
- seed 123 acc_mcgtta: 91.07% [83.93,98.21]
- seed 123 f1_base: 88.69% [75.73,97.56]
- seed 123 f1_mcgtta: 86.32% [73.08,96.15]
- seed 123 Δ(mcgtta-base): acc -1.79 pp, F1 -2.37 pp

## D. LGG patient recall Wilson 95% CIs

- seed 42 base: 11/12 = 91.7% Wilson [64.6,98.5]
- seed 42 mcgtta: 11/12 = 91.7% Wilson [64.6,98.5]
- seed 123 base: 9/12 = 75.0% Wilson [46.8,91.1]
- seed 123 mcgtta: 9/12 = 75.0% Wilson [46.8,91.1]
- pooled base (2 seeds): 20/24 = 83.3% Wilson [64.1,93.3]
- pooled mcgtta (2 seeds): 20/24 = 83.3% Wilson [64.1,93.3]