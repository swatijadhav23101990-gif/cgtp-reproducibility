"""Measured collusion-signal values on the generated networks (quoted in Section 5.5, 'detector-aware' scenario D).

Reports, over seeds 0-19 (n = 100, 10% colluders, 10% Sybils, organizational honest clusters):
  - mean reciprocity R, neighborhood overlap J and cycle signal S on colluder->colluder edges, per scenario,
  - the share of those edges with a non-zero cycle (S > 0) or overlap (J > 0) signal,
  - the same means on honest->honest edges (reference).
Usage:  PYTHONPATH=src python experiments/scenario_signal_audit.py
"""
import numpy as np
from cgtp_sim import *

def audit(scn, seeds=range(20)):
    cc = {"R": [], "J": [], "S": [], "S>0": [], "J>0": []}; hh = {"R": [], "J": [], "S": []}
    for s in seeds:
        Craw, _, lab, _ = gen_network(100, .1, .1, scn, "orgs", seed=s)
        C, _ = row_normalise(Craw); i, j, R, J, S = collusion_features(C)
        m = (lab[i] == COLLUDER) & (lab[j] == COLLUDER); h = (lab[i] == HONEST) & (lab[j] == HONEST)
        cc["R"].append(R[m].mean()); cc["J"].append(J[m].mean()); cc["S"].append(S[m].mean()); cc["S>0"].append((S[m] > 0).mean()); cc["J>0"].append((J[m] > 0).mean())
        hh["R"].append(R[h].mean()); hh["J"].append(J[h].mean()); hh["S"].append(S[h].mean())
    return {k: float(np.mean(v)) for k, v in cc.items()}, {k: float(np.mean(v)) for k, v in hh.items()}

if __name__ == "__main__":
    print("colluder->colluder edges (mean over 20 seeds)")
    for scn in ["A", "B", "C", "D"]:
        c, h = audit(scn)
        print(f"  scenario {scn}: R {c['R']:.4f}  J {c['J']:.3f}  S {c['S']:.4f} | share with S>0 {c['S>0']:.2f}, with J>0 {c['J>0']:.2f}   [honest->honest: R {h['R']:.4f} J {h['J']:.3f} S {h['S']:.4f}]")
