"""
C66 addendum (information only, no API): rule 5's E26 components per run in S1 (best lag, max-lag
death responsiveness, caution SD, attack), from results/step19/arm3_qwen_runs.npz, using step 8's
per-run helpers exactly as C66's score.

Usage:  py -3.14 experiments/step19_rule5_e26.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
import step12_n15k_checks as s12  # noqa: E402
import step8_plateau_followup as s8  # noqa: E402
import step7_real_plateau_check as rp  # noqa: E402
from step5_arm3_runs import death_resp  # noqa: E402

a = np.load(os.path.join(HERE, "..", "results", "step19", "arm3_qwen_runs.npz"))
g = lambda f: np.array([a[f"q5|S1|{s}#{f}"] for s in s12.SEEDS])  # noqa: E731
sig, cau, prev, exp_, S = s12.sig28(g("deaths")), g("caution"), g("prevalence"), g("exposed"), g("S")
active = (exp_ + prev) > 0
dr0 = death_resp(sig, cau, exp_ + prev)
print(f"thresholds: (i) max-lag DR >= {rp.DR_MIN}; (ii) caution SD >= {rp.SD_MIN}; (iii) attack >= {rp.ATTACK_MIN}")
print("seed | best lag | max-lag DR | lag-0 DR | caution SD | mean caution | caution min-max | attack | (i)/(ii)/(iii)")
for s in range(len(S)):
    drL, lag = s8.lag_dr(sig[s], cau[s], active[s])
    m = active[s] & np.isfinite(cau[s])
    sd, mc = float(np.std(cau[s][m], ddof=1)), float(np.mean(cau[s][m]))
    att = 1 - S[s, -1]
    print(f"{s} | {lag} | {drL:+.3f} | {dr0[s]:+.3f} | {sd:.3f} | {mc:.3f} | {cau[s][m].min():.3f}-{cau[s][m].max():.3f} | "
          f"{att:.3f} | {drL >= rp.DR_MIN}/{sd >= rp.SD_MIN}/{att >= rp.ATTACK_MIN}")
e = s8.per_run_rev(sig, cau, prev, exp_, S)
print(f"verdict {e['verdict_rev']}: runs meeting (i)/(ii)/(iii)/all {e['pass_iL']}/{e['pass_ii']}/{e['pass_iii']}/{e['all_rev']}")
