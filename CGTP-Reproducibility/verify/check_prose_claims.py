"""Check the *prose* claims of Section 5.5 / Section 6 (direction, range, "monotone", "within one SD" ...) that the
table checker cannot see.  FAIL = claim contradicted by the results (exit 1).  WARN = claim is true in spirit but the
wording is imprecise or only valid on part of the evidence (exit 0; fix the text).

Usage: python verify/check_prose_claims.py [results.json] [aux.json]
"""
import json, math, sys
import numpy as np
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results/results.json", encoding="utf-8"))
A = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "results/aux.json", encoding="utf-8"))
M = R["main"]; P4 = ["EigenTrust", "PageRank", "CGTP (β=3)", "CGTP (β*)"]
npass = 0; fails = []; warns = []
def ok(c, t):
    global npass
    if c: npass += 1
    else: fails.append(t)
def warn(c, t):
    if not c: warns.append(t)

# ---- Table 8 narrative
ok(all(abs(M[m]["rec"][0] - .5) < .03 for m in P4), "recall ~0.5 for propagation methods (F1 'reflects Sybil detection only')")
ok(all(M[m]["rec_c"][0] == 0 for m in ["EigenTrust","PageRank","PeerTrust","CGTP (β=3)","CGTP (β*)"]) and abs(M["SybilRank"]["rec_c"][0] - .56) < .005, "colluder recall 0 except SybilRank 0.56")
f1 = [M[m]["f1"][0] for m in P4]; ok(.635 <= min(f1) and max(f1) <= .662, "F1 0.64-0.66 for propagation methods")
ok(M["SybilRank"]["auc"][0] == max(M[m]["auc"][0] for m in M), "SybilRank has the best AUC")
ok(M["PeerTrust"]["auc"][0] < .5, "PeerTrust AUC < 0.5")
ok(all(M[m]["fpr"][0] < .01 for m in ["EigenTrust","PageRank","SybilRank","CGTP (β=3)","CGTP (β*)"]), "calibrated honest FPR < 1%")
ok(M["CGTP (β*)"]["f1"][0] < M["EigenTrust"]["f1"][0], "beta* F1 lower than EigenTrust")
ok(M["CGTP (β*)"]["tlr"][0] > M["EigenTrust"]["tlr"][0], "beta* TLR_w higher than EigenTrust")
for m, e in {"EigenTrust": .110, "CGTP (β=3)": .106, "CGTP (β*)": .076}.items():
    c, s, h = (M[m][k][0] for k in ("share_c", "share_s", "share_h")); ok(abs((c + s) / h - e) < .0006, f"TLR_m {m} = {e}")
# stats signs
st = R["stats"]; ok(st["auc"]["CGTP(β=3) vs EigenTrust"]["mean_diff"] > 0, "beta=3 AUC gain positive")
# ---- ablation / signal table
ab = R["ablation"]["3"]; base = ab["No penalty (β=0)"]["auc"][0]
dm = max(abs(v["auc"][0] - base) for v in ab.values()); ok(dm <= .0235 and dm < min(v["auc"][1] for v in ab.values()), "beta=3 ablation: no variant differs >0.023 AUC, < 1 SD")
ab2 = R["ablation"]["*"]
ok(abs(ab2["R only"]["auc"][0] - ab2["Full (R+J+S)"]["auc"][0]) < .002 and ab2["J only"]["auc"][0] - ab2["No penalty (β=0)"]["auc"][0] < .002, "R alone ~ full; J alone ~ no penalty")
ok(ab2["w/o J (R+S)"]["auc"][0] - ab2["Full (R+J+S)"]["auc"][0] < ab2["Full (R+J+S)"]["auc"][1], "removing J: gain within 1 SD")
phi = {k: v[3] for k, v in A["phi"].items()}
ok(abs(phi["C→C"] - .080) < 5e-4 and abs(phi["H→H"] - .025) < 5e-4 and abs(phi["H→C (bridge)"] - .008) < 5e-4, "mean Phi 0.080/0.025/0.008")
gap = 100 * (math.exp(-3 * phi["H→H"]) - math.exp(-3 * phi["C→C"])); fac = math.exp(-50 * phi["H→H"]) / math.exp(-50 * phi["C→C"])
ok(abs(fac - 15) < 1, "e^{-50 Phi} ratio about 15")
ok(abs(gap - 14) < .5, f"penalty factors differ by about 14 percentage points at beta=3 (computed {gap:.1f})")
# ---- sensitivity
sl, sa, sw = R["sens_lambda"], R["sens_alpha"], R["sens_w"]
ok(abs(sl["0.01"]["auc"][0] - .805) < 5e-4 and abs(sl["0.5"]["auc"][0] - .782) < 5e-4, "lambda AUC 0.805 -> 0.782")
a = [sa[k]["auc"][0] for k in sa]; ok(max(a) - min(a) < .012, "alpha leaves AUC nearly unchanged")
ok(abs(sa["0.05"]["fpr"][0] - .139) < 5e-4 and abs(sa["0.5"]["fpr"][0] - .627) < 5e-4, "alpha FPR 0.139 -> 0.627")
wa = {k: v["auc"][0] for k, v in sw.items()}; ok(max(wa, key=wa.get).startswith("R-heavy") and min(wa, key=wa.get).startswith("J-heavy"), "R-heavy best, J-heavy worst")
cal = R["cal_beta"]; bs = sorted(cal, key=float); auc = {b: cal[b]["auc"][0] for b in bs}; tlr = {b: cal[b]["tlr"][0] for b in bs}
ok(max(auc, key=auc.get) == "50", "beta*=50 argmax AUC on calibration seeds")
ok(all(abs(auc[b] - auc["0"]) < .015 for b in bs if float(b) <= 3), "AUC ~ unpenalised for beta<=3")
ok(auc["100"] < auc["50"] and auc["200"] < auc["100"], "AUC falls for beta>=100")
tb = [b for b in bs if float(b) >= 1]; ok(all(tlr[tb[i]] <= tlr[tb[i + 1]] for i in range(len(tb) - 1)), "TLR_w non-decreasing in beta")
# ---- size scaling
S = R["sizes"]; ns = sorted(S, key=int)
ok(all(.60 <= S[n][m]["f1"][0] <= .70 for n in ns for m in P4), "propagation-method F1 near 0.65 at every size")
syb = [S[n]["SybilRank"]["auc"][0] for n in ns]
ok(min(syb) >= .9855 and max(syb) <= .9945, "SybilRank AUC stays between 0.986 and 0.994 at every size (computed " + ", ".join(f"{x:.3f}" for x in syb) + ")")
# ---- runtime (machine dependent: only ordering/shape is checked)
rt = R["runtime"]; r = [rt[n]["CGTP"]["ms"][0] for n in ["100", "250", "500", "1000"]]
ok(all(rt[n]["CGTP"]["ms"][0] > rt[n]["EigenTrust"]["ms"][0] for n in rt), "CGTP slower than EigenTrust at every n")
ok(np.polyfit(np.log([100, 250, 500, 1000]), np.log(r), 1)[0] < 2.0, "runtime grows far slower than O(n^3)")
for n, t in {"100": 1.65, "250": 1.79, "500": 2.64, "1000": 4.49}.items():
    warn(abs(rt[n]["CGTP"]["ms"][0] / t - 1) < .5, f"CGTP runtime n={n}: this machine {rt[n]['CGTP']['ms'][0]:.2f} ms vs text {t} (machine-dependent; text already says 'indicative only')")
# ---- scope warnings that need the extension sweep, if present
import os
ext = "results_extension/beta_sweep.json"
if os.path.exists(ext):
    E = json.load(open(ext, encoding="utf-8"))
    ok(E["A"]["100"]["p_vs_beta0"] > .05 and all(E["D"][b]["auc_mean"] < E["D"]["0"]["auc_mean"] for b in ["3", "10", "20", "30", "50", "100"]),
       "beta=100 is not better than beta=0 in scenario A (p>0.05) and every beta>0 lowers the AUC in scenario D (Fig. 13 / Section 5.5)")
    ok(max(E["B"], key=lambda b: E["B"][b]["auc_mean"]) == "30" and max(E["A"], key=lambda b: E["A"][b]["auc_mean"]) == "50" and max(E["C"], key=lambda b: E["C"][b]["auc_mean"]) == "50", "AUC maxima over beta: A at 50, B at 30, C at 50 (Section 5.5)")
print(f"PASS {npass}   FAIL {len(fails)}   WARN {len(warns)}")
for f in fails: print("  FAIL:", f)
for w in warns: print("  WARN:", w)
sys.exit(1 if fails else 0)
