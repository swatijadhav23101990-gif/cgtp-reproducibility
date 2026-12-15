"""Check the numbers printed in Tables 8-12 of the manuscript (.docx) against the executed results.

Usage: python verify/check_docx_tables.py MANUSCRIPT.docx [results.json] [aux.json]
Reads the tables directly from the Word file (Table N = N-th table), so it verifies what a reader of the submitted document sees.
Requires: pip install python-docx
"""
import json, math, re, sys
from docx import Document
doc = Document(sys.argv[1])
R = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "results/results.json", encoding="utf-8"))
A = json.load(open(sys.argv[3] if len(sys.argv) > 3 else "results/aux.json", encoding="utf-8"))
T = [[[c.text.strip() for c in r.cells] for r in t.rows] for t in doc.tables]
npass, fails = 0, []
def num(s):
    m = re.match(r"\s*(-?[\d.]+)\s*(?:±\s*([\d.]+))?", s.replace("−", "-")); return (float(m.group(1)), float(m.group(2)) if m.group(2) else None) if m else None
def dec(s):
    m = re.search(r"\.(\d+)", s.split("±")[0]); return len(m.group(1)) if m else 0
def chk(label, cell, got_mean, got_sd=None, scale=1.0):
    global npass
    v = num(cell)
    if v is None: fails.append(f"{label}: cannot read '{cell}'"); return
    d = dec(cell); tol = 0.5 * 10 ** (-d) + 1e-9
    ok = abs(v[0] - got_mean * scale) <= tol and (v[1] is None or got_sd is None or abs(v[1] - got_sd * scale) <= 0.5 * 10 ** (-dec(cell.split("±")[1])) + 1e-9)
    if ok: npass += 1
    else: fails.append(f"{label}: document '{cell}' vs executed {got_mean*scale:.4f}" + (f" ± {got_sd*scale:.4f}" if got_sd is not None else ""))
MAP = {"EigenTrust (pre-trusted)": "EigenTrust", "PageRank": "PageRank", "PeerTrust (simplified)": "PeerTrust", "SybilRank (simplified)": "SybilRank", "CGTP (β = 3)": "CGTP (β=3)", "CGTP (β* = 50)": "CGTP (β*)"}
MN = {k.replace(" ", ""): v for k, v in MAP.items()}
# Table 8
for row in T[7][1:]:
    r = R["main"][MN[row[0].strip().replace(" ", "")]]
    for col, k in zip(row[1:7], ["prec", "rec", "f1", "fpr", "auc", "tlr"]): chk(f"T8 {row[0]} {k}", col, r[k][0], r[k][1])
    chk(f"T8 {row[0]} Rec_c", row[7], r["rec_c"][0])
# Table 9
sc = None
for row in T[8][1:]:
    if row[0].strip(): sc = row[0].strip()[0]
    r = R["scenarios"][sc][MN[row[1].strip().replace(" ", "")]]
    chk(f"T9 {sc} {row[1]} AUC", row[2], r["auc"][0], r["auc"][1]); chk(f"T9 {sc} {row[1]} share", row[3], r["share_c"][0], None, 100); chk(f"T9 {sc} {row[1]} TLR_w", row[4], r["tlr"][0], r["tlr"][1])
# Table 10
VMAP = {"Full (R+J+S)": "Full (R+J+S)", "w/o R (J+S)": "w/o R (J+S)", "w/o J (R+S)": "w/o J (R+S)", "w/o S (R+J)": "w/o S (R+J)", "R only": "R only", "J only": "J only", "S only": "S only", "No penalty (β = 0)": "No penalty (β=0)"}
VN = {k.replace(" ", ""): v for k, v in VMAP.items()}
for row in T[9][1:]:
    v = VN[row[0].strip().replace(" ", "")]; a3, ab = R["ablation"]["3"][v], R["ablation"]["*"][v]
    chk(f"T10 {v} AUC3", row[1], a3["auc"][0], a3["auc"][1]); chk(f"T10 {v} AUC*", row[2], ab["auc"][0], ab["auc"][1]); chk(f"T10 {v} TLRw*", row[3], ab["tlr"][0], ab["tlr"][1]); chk(f"T10 {v} share*", row[4], ab["share_c"][0], None, 100)
# Table 11
for row in T[10][1:]:
    k = row[0].strip().replace("→", "→"); v = A["phi"][k]
    chk(f"T11 {k} R", row[1], v[0]); chk(f"T11 {k} J", row[2], v[1]); chk(f"T11 {k} S", row[3], v[2]); chk(f"T11 {k} Phi", row[4], v[3]); chk(f"T11 {k} edges", row[5], v[4])
    chk(f"T11 {k} e^-3Phi", row[6], math.exp(-3 * v[3])); chk(f"T11 {k} e^-50Phi", row[7], math.exp(-50 * v[3]))
# Table 12
for row in T[11][1:]:
    lab = row[0].strip().replace(" ", "")
    m = re.match(r"([λα])=([\d.]+)$", lab)
    if m: r = R["sens_lambda" if m.group(1) == "λ" else "sens_alpha"][m.group(2).rstrip("0").rstrip(".") if "." in m.group(2) and m.group(2) not in ("0.01", "0.05", "0.1", "0.15", "0.2", "0.3", "0.5") else m.group(2)]
    else:
        key = {"equal": "equal 1/3,1/3,1/3", "R-heavy": "R-heavy .6,.2,.2", "J-heavy": "J-heavy .2,.6,.2", "S-heavy": "S-heavy .2,.2,.6"}
        kk = next((v for k_, v in key.items() if k_ in row[0]), None)
        if kk is None: fails.append(f"T12 unreadable row label '{row[0]}'"); continue
        r = R["sens_w"][kk]
    chk(f"T12 {row[0]} AUC", row[1], r["auc"][0], r["auc"][1]); chk(f"T12 {row[0]} TLRw", row[2], r["tlr"][0], r["tlr"][1]); chk(f"T12 {row[0]} FPR", row[3], r["fpr"][0], r["fpr"][1])
print(f"Tables 8-12 as printed in {sys.argv[1]}: PASS {npass}  FAIL {len(fails)}")
for f in fails: print("  FAIL:", f)
sys.exit(1 if fails else 0)
