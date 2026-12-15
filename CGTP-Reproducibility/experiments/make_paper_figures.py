"""Draw every data figure of the manuscript directly from numbers.
Figs 6-9 : parsed from the manuscript's own tables (Tables 3-7), so the graph cannot disagree with the table.
Figs 10-13: from the verified results files (results.json reproduced bit-for-bit on three environments; beta_sweep.json reproduced in CI).
"""
import json, re, sys, os, argparse
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ap = argparse.ArgumentParser()
ap.add_argument("--paper", default="manuscript/CGTP_Ledger_FINAL_clean.docx"); ap.add_argument("--results", default="results/results.json")
ap.add_argument("--extension", default="results_extension/beta_sweep.json"); ap.add_argument("--outdir", default="figures/paper")
A_ = ap.parse_args(); OUT = A_.outdir.rstrip("/") + "/"; os.makedirs(OUT, exist_ok=True)
from docx import Document
TABLES = [[[c.text.strip() for c in r.cells] for r in t.rows] for t in Document(A_.paper).tables]    # Table N = N-th table of the Word file
R = json.load(open(A_.results, encoding="utf8")); E = json.load(open(A_.extension, encoding="utf8"))
DPI = 500
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 8, "axes.linewidth": 0.5, "axes.edgecolor": "black",
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.grid": True, "grid.color": "#d9d9d9",
    "grid.linewidth": 0.25, "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 7, "axes.labelsize": 8, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "axes.titlesize": 8, "lines.linewidth": 1.0, "lines.markersize": 3.5, "savefig.dpi": DPI})
PUR, PUR2, PUR3, G1, G2, G3 = "#4b2a85", "#8a63c7", "#c3aee3", "#262626", "#7a7a7a", "#bdbdbd"
W = 5.5   # inches (14 cm)

def table(num):
    """Rows of Table `num`, read from the manuscript's Word file (header row first)."""
    return TABLES[num - 1]
def ms_(s):   # "0.310 ± 0.133" -> (mean, sd)
    m = re.match(r"\s*([\d.]+)\s*(?:±\s*([\d.]+))?", s); return float(m.group(1)), (float(m.group(2)) if m.group(2) else 0.0)
def panel(fig, ax, lab):
    p = ax.get_position(); fig.text((p.x0 + p.x1) / 2, 0.012, lab, ha="center", va="bottom", fontsize=8)
def save(fig, name): fig.savefig(OUT + name, dpi=DPI); plt.close(fig); print("saved", name)

# ---------------- Fig 6 : Table 5 ----------------
t5 = table(5)[1:]; r = [float(x[0]) for x in t5]; col = lambda k: [float(x[k]) for x in t5]
fig, ax = plt.subplots(figsize=(W, 2.9)); fig.subplots_adjust(left=.09, right=.985, top=.97, bottom=.2)
for k, (lab, c, mk) in enumerate([("Precision", PUR, "o"), ("Recall", G2, "s"), ("F1-score", PUR2, "^"), ("Honest-node FPR", G1, "D")], start=1):
    ax.plot(r, col(k), color=c, marker=mk, label=lab, ls="--" if lab.startswith("Honest") else "-")
ax.set_xlabel("Threshold multiplier r (θ = r/n)"); ax.set_ylabel("Mean score"); ax.set_ylim(-0.02, 1.04); ax.set_xticks(r); ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.5, 1.0), columnspacing=1.2, handlelength=1.8)
ax.axvline(1.0, color="#999", lw=.5, ls=":"); ax.text(1.04, 0.72, "θ = 1/n", fontsize=6.5, color="#555", rotation=90, va="center")
fig.subplots_adjust(top=.9); save(fig, "fig6.png")

# ---------------- Fig 7 : Table 4 (+ pooled values of Table 3) ----------------
t4 = table(4)[1:]; sizes = [100, 250, 500, 1000]; f1 = {"CGTP": [], "PageRank": []}
for row in t4:
    nm = "CGTP" if "CGTP" in row[0] else "PageRank"; f1[nm].append(float(row[1].split(";")[2]))
t3 = {r_[0]: ms_(r_[3]) for r_ in table(3)[1:]}
pt = t3["PeerTrust proxy"][0]; sr = t3["SybilRank proxy"][0]
fig, ax = plt.subplots(figsize=(W, 3.0)); fig.subplots_adjust(left=.1, right=.985, top=.82, bottom=.18)
ax.plot(sizes, f1["CGTP"], color=PUR, marker="o", label="CGTP"); ax.plot(sizes, f1["PageRank"], color=G2, marker="s", ls="--", label="PageRank = EigenTrust proxy")
ax.axhline(pt, color=PUR2, ls="-.", lw=.9, label=f"PeerTrust proxy (pooled over sizes, {pt:.3f})"); ax.axhline(sr, color=G1, ls=":", lw=1.1, label=f"SybilRank proxy (pooled over sizes, {sr:.3f})")
ax.set_xscale("log"); ax.set_xticks(sizes); ax.set_xticklabels(sizes); ax.minorticks_off(); ax.set_ylim(0.3, 0.5); ax.set_xlabel("Number of validators n"); ax.set_ylabel("F1-score at θ = 1/n")
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.0), columnspacing=1.0); save(fig, "fig7.png")

# ---------------- Fig 8 : Table 6 ----------------
t6 = table(6)[1:]; d = {(x[0].lower()[:3], x[1]): ms_(x[2]) for x in t6}
fig, ax = plt.subplots(figsize=(W, 2.8)); fig.subplots_adjust(left=.11, right=.985, top=.9, bottom=.2); w = .3
scs = [("sta", "Standard"), ("ada", "Adaptive-style asymmetric/acyclic")]
for k, (m, c, h) in enumerate([("CGTP", PUR, ""), ("PageRank", G3, "///")]):
    v = [d[(s, m)][0] for s, _ in scs]; sd = [d[(s, m)][1] for s, _ in scs]; x = np.arange(2) + (k - .5) * w
    ax.bar(x, v, w, yerr=sd, color=c, hatch=h, edgecolor="black", linewidth=.5, label=m, capsize=2.5, error_kw={"lw": .6})
    for xi, vi, si in zip(x, v, sd): ax.text(xi, vi + si + .0012, f"{vi:.5f}", ha="center", va="bottom", fontsize=6.3)
ax.set_xticks(range(2)); ax.set_xticklabels([n for _, n in scs]); ax.set_ylabel("Edge-flow trust leakage ratio"); ax.set_ylim(0, 0.058); ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.0)); ax.grid(axis="x", visible=False); save(fig, "fig8.png")

# ---------------- Fig 9 : Table 7 ----------------
t7 = table(7)[1:]; grp = {}
for x in t7: grp.setdefault(x[0], []).append((float(x[1]), ms_(x[3]), float(x[4])))
fig, axs = plt.subplots(2, 3, figsize=(W, 3.7), sharex="col"); fig.subplots_adjust(left=.1, right=.985, top=.93, bottom=.17, wspace=.42, hspace=.14)
for j, (k, xl) in enumerate([("beta", "β"), ("lambda", "λ"), ("threshold", "θ")]):
    xs = [a for a, _, _ in grp[k]]; fm = [b[0] for _, b, _ in grp[k]]; fs = [b[1] for _, b, _ in grp[k]]; tl = [c for _, _, c in grp[k]]
    axs[0, j].errorbar(xs, fm, yerr=fs, color=PUR, marker="o", capsize=2, elinewidth=.6); axs[1, j].plot(xs, tl, color=G1, marker="s", ls="--")
    axs[1, j].set_xlabel(xl); axs[0, j].set_xticks(xs) if k != "lambda" else axs[0, j].set_xticks([0, .05, .1]); axs[0, j].tick_params(labelbottom=False)
    axs[1, j].set_xticks(xs) if k != "lambda" else axs[1, j].set_xticks([0, .05, .1])
    axs[0, j].set_ylim(.6, 1.0)
    if j == 0: axs[0, j].set_ylabel("Mean F1 ± SD"); axs[1, j].set_ylabel("Mean TLR (mass)")
    panel(fig, axs[1, j], f"({'abc'[j]})")
axs[1, 2].set_ylim(.045, .056); save(fig, "fig9.png")

# ---------------- Fig 10 : Table 9 (results) ----------------
S = R["scenarios"]; sc = ["A", "B", "C", "D"]; sel = [("EigenTrust", "EigenTrust (pre-trusted)", G1, "\\\\\\"), ("SybilRank", "SybilRank (simplified)", G3, ""), ("CGTP (β=3)", "CGTP, β = 3", PUR3, "///"), ("CGTP (β*)", "CGTP, β* = 50", PUR, "")]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.9)); fig.subplots_adjust(left=.085, right=.99, top=.84, bottom=.27, wspace=.25); w = .2
for k, (key, lab, c, h) in enumerate(sel):
    x = np.arange(4) + (k - 1.5) * w
    axs[0].bar(x, [S[s][key]["auc"][0] for s in sc], w, yerr=[S[s][key]["auc"][1] for s in sc], color=c, hatch=h, edgecolor="black", linewidth=.4, capsize=1.5, error_kw={"lw": .5}, label=lab)
    axs[1].bar(x, [100 * S[s][key]["share_c"][0] for s in sc], w, color=c, hatch=h, edgecolor="black", linewidth=.4)
axs[0].axhline(.5, color="black", ls=":", lw=.7); axs[0].set_ylim(.4, 1.05); axs[0].set_ylabel("AUC (malicious vs honest)")
axs[1].axhline(10, color="black", ls=":", lw=.7); axs[1].text(3.45, 10.3, "uniform share", fontsize=6.3, ha="right"); axs[1].set_ylim(0, 14); axs[1].set_ylabel("Colluders’ share of total trust (%)")
for a in axs: a.set_xticks(range(4)); a.set_xticklabels(["A\nring", "B\nclique", "C\nSybil-\nassisted", "D\ndetector-\naware"], fontsize=6.8); a.grid(axis="x", visible=False)
fig.legend(*axs[0].get_legend_handles_labels(), ncol=4, loc="upper center", bbox_to_anchor=(.5, 1.0), fontsize=6.6, columnspacing=1.0, handlelength=1.5)
panel(fig, axs[0], "(a)"); panel(fig, axs[1], "(b)"); save(fig, "fig10.png")

# ---------------- Fig 11 : Table 10 ablation ----------------
ab3, abs_ = R["ablation"]["3"], R["ablation"]["*"]; names = list(ab3)[::-1]
lab = {"Full (R+J+S)": "Full (R + J + S)", "w/o R (J+S)": "Without R (J + S)", "w/o J (R+S)": "Without J (R + S)", "w/o S (R+J)": "Without S (R + J)", "R only": "R only", "J only": "J only", "S only": "S only", "No penalty (β=0)": "No penalty (β = 0)"}
fig, ax = plt.subplots(figsize=(W, 3.1)); fig.subplots_adjust(left=.24, right=.955, top=.88, bottom=.17); h = .38; y = np.arange(len(names))
ax.barh(y + h / 2, [ab3[n]["auc"][0] for n in names], h, xerr=[ab3[n]["auc"][1] for n in names], color=PUR3, edgecolor="black", linewidth=.4, hatch="///", capsize=1.5, error_kw={"lw": .5}, label="β = 3")
ax.barh(y - h / 2, [abs_[n]["auc"][0] for n in names], h, xerr=[abs_[n]["auc"][1] for n in names], color=PUR, edgecolor="black", linewidth=.4, capsize=1.5, error_kw={"lw": .5}, label="β* = 50")
ax.axvline(ab3["No penalty (β=0)"]["auc"][0], color="black", ls=":", lw=.8); ax.set_yticks(y); ax.set_yticklabels([lab[n] for n in names]); ax.set_xlim(.5, .95); ax.set_xlabel("AUC (mean ± SD over 20 seeds; dotted line = no penalty)"); ax.grid(axis="y", visible=False)
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.0)); save(fig, "fig11.png")

# ---------------- Fig 12 : calibration of beta ----------------
cal = R["cal_beta"]; bs = sorted(cal, key=float); xs = range(len(bs))
fig, axs = plt.subplots(1, 3, figsize=(W, 2.5)); fig.subplots_adjust(left=.085, right=.99, top=.95, bottom=.31, wspace=.45)
for a, k, yl, c in zip(axs, ["auc", "fpr", "tlr"], ["AUC (malicious vs honest)", "Honest FPR at θ = 0.5/n", "Trust-weighted leakage TLR_w"], [PUR, G2, G1]):
    m = np.array([cal[b][k][0] for b in bs]); s = np.array([cal[b][k][1] for b in bs]); a.errorbar(xs, m, yerr=s, color=c, marker="o", capsize=2, elinewidth=.6)
    a.set_xticks(list(xs)); a.set_xticklabels([f"{float(b):g}" for b in bs], fontsize=6, rotation=45); a.set_xlabel("β"); a.set_ylabel(yl, fontsize=7.3)
for i, a in enumerate(axs): panel(fig, a, f"({'abc'[i]})")
ib = bs.index("50")
for a in axs: a.axvline(ib, color="#777", ls=":", lw=.7)
axs[0].text(ib + .15, axs[0].get_ylim()[0] + .004, "β* = 50", fontsize=6.5, color="#444"); save(fig, "fig12.png")

# ---------------- Fig 13 : extension, beta per scenario ----------------
B = ["0", "3", "10", "20", "30", "50", "100"]; xs = np.arange(len(B)); sty = {"A": (G3, "o", "-"), "B": (PUR2, "s", "-"), "C": (PUR, "^", "-"), "D": (G1, "D", "--")}
nm = {"A": "A ring", "B": "B clique", "C": "C Sybil-assisted", "D": "D detector-aware"}
fig, axs = plt.subplots(1, 2, figsize=(W, 2.8)); fig.subplots_adjust(left=.085, right=.99, top=.84, bottom=.24, wspace=.26)
for s, (c, mk, ls) in sty.items():
    axs[0].errorbar(xs, [E[s][b]["auc_mean"] for b in B], yerr=[E[s][b]["auc_sd"] for b in B], color=c, marker=mk, ls=ls, capsize=1.5, elinewidth=.5, label=nm[s])
    axs[1].plot(xs, [E[s][b]["colluder_share_pct"] for b in B], color=c, marker=mk, ls=ls)
for a, yl in zip(axs, ["AUC (malicious vs honest)", "Colluders’ share of total trust (%)"]):
    a.set_xticks(xs); a.set_xticklabels(B); a.set_xlabel("Penalty strength β (β = 0: no penalty)"); a.set_ylabel(yl)
axs[1].axhline(10, color="black", ls=":", lw=.7)
h_, l_ = axs[0].get_legend_handles_labels(); h_.append(plt.Line2D([], [], color="black", ls=":", lw=.7)); l_.append("uniform share (10%)")
fig.legend(h_, l_, ncol=5, loc="upper center", bbox_to_anchor=(.5, 1.0), fontsize=6.5, columnspacing=0.9, handlelength=1.6)
panel(fig, axs[0], "(a)"); panel(fig, axs[1], "(b)"); save(fig, "fig13.png")
