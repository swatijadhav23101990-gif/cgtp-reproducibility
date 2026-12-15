"""Internal-consistency audit of the manuscript (.docx): tables vs tables, tables vs arithmetic, text vs tables.
Used for the parts of the paper whose code is not in the repository (Sections 5.1-5.4, 5.6, Tables 3-7 and 13).
Usage: python verify/check_internal_consistency.py MANUSCRIPT.docx      (requires python-docx)
"""
import re, sys
from docx import Document
D = Document(sys.argv[1]); TB = [[[c.text.strip() for c in r.cells] for r in t.rows] for t in D.tables]
TXT = "\n".join(p.text for p in D.paragraphs)
res = []
def ok(c, name, detail=""): res.append((bool(c), name, detail))
def ms(s):
    m = re.match(r"\s*(-?[\d.]+)\s*(?:±\s*([\d.]+))?", s); return float(m.group(1)), (float(m.group(2)) if m.group(2) else None)
near = lambda a, b, t: abs(a - b) <= t
# ---- Tables 3, 4, 5 (indices 2, 3, 4)
t3 = {r[0]: [ms(x)[0] for x in r[1:]] for r in TB[2][1:]}
cg = t3["CGTP"]; pr = t3["PageRank = EigenTrust proxy"]
rows4 = {r[0]: [float(x) for x in r[1].split(";")] for r in TB[3][1:]}
for nm, ref in (("CGTP", cg), ("PageRank", pr)):
    sizes = [rows4[f"{n} – {nm}"] for n in (100, 250, 500, 1000)]
    for k, lab in enumerate(["precision", "recall", "F1"]):
        m = sum(s[k] for s in sizes) / 4; ok(near(m, ref[k], 0.0015), f"Table 4 size-average of {nm} {lab} = Table 3", f"{m:.4f} vs {ref[k]}")
    fp = sum(s[3] for s in sizes) / 4
    if nm == "CGTP": ok(near(fp, 0.430, 0.002), "Table 4 size-average CGTP honest FPR = 0.430 quoted in text", f"{fp:.4f}")
t5 = {float(r[0]): [float(x) for x in r[1:]] for r in TB[4][1:]}
ok(all(near(t5[1.0][i], cg[i], 5e-4) for i in range(3)), "Table 5 row r = 1 equals Table 3 CGTP (precision, recall, F1)")
ok(len({v[4] for v in t5.values()}) == 1 and near(t5[1.0][4], cg[3], 5e-4), "Table 5 ROC-AUC constant over r and equal to Table 3")
ok(all(t5[a][1] <= t5[b][1] for a, b in zip(sorted(t5), sorted(t5)[1:])), "Table 5 recall non-decreasing in r"); ok(all(t5[a][3] <= t5[b][3] for a, b in zip(sorted(t5), sorted(t5)[1:])), "Table 5 honest FPR non-decreasing in r")
# ---- pooled confusion counts quoted in text
m = re.search(r"TP = ([\d,]+), FP = ([\d,]+), FN = ([\d,]+) and TN = ([\d,]+)", TXT); TP, FP, FN, TN = [int(x.replace(",", "")) for x in m.groups()]
N = TP + FP + FN + TN; ok(N == 55500 and N == 5 * 6 * (100 + 250 + 500 + 1000), "pooled counts sum to 55,500 = 5 seeds x 6 fractions x (100+250+500+1000)", str(N))
ok(near(TP / (TP + FP), 0.308, 5e-4) and near(TP / (TP + FN), 0.920, 5e-4) and near(2 * TP / (2 * TP + FP + FN), 0.462, 5e-4) and near(FP / (FP + TN), 0.437, 5e-4), "micro-averaged precision/recall/F1/FPR quoted in text follow from the pooled counts")
ok(near((TP + FN) / N, 0.175, 5e-4) and "9,710/55,500" in TXT and TP + FN == 9710, "pooled prevalence 9,710/55,500 = 0.175 = mean malicious fraction (5..30% -> 17.5%)")
ok(120 * 8 * 6 == 5760 and "5,760" in TXT, "5,760 method-threshold records = 120 instances x 8 methods x 6 thresholds")
# ---- Table 6 vs text
t6 = {(r[0], r[1]): ms(r[2]) for r in TB[5][1:]}
for key, (a, b) in {("standard", "CGTP"): (0.03007, 0.01791), ("standard", "PageRank"): (0.02980, 0.01769)}.items(): ok(t6[key] == (a, b), f"Table 6 {key} matches value quoted in text")
ok(near(0.175 / t6[("standard", "CGTP")][0], 6, 0.3), "'about six times lower than the average malicious fraction 0.175' (ratio %.2f)" % (0.175 / t6[("standard", "CGTP")][0]))
# ---- Table 7 (TypeScript, n = 30)
t7 = [(r[0], float(r[1]), int(r[2]), ms(r[3])[0], float(r[4])) for r in TB[6][1:]]
for g in ("beta", "lambda", "threshold"): ok(sum(r[2] for r in t7 if r[0] == g) == 360, f"Table 7 runs of '{g}' sum to 360 = 72 combinations x 5 seeds")
b = {r[1]: r for r in t7 if r[0] == "beta"}; l = {r[1]: r for r in t7 if r[0] == "lambda"}
ok(b[0.0][3] == 0.816 and b[5.0][3] == 0.851 and b[0.0][4] == 0.0577 and b[5.0][4] == 0.0427, "text quotes of beta sweep (F1 0.816->0.851; TLR 0.0577->0.0427) equal Table 7")
ok(l[0.0][3] == 0.845 and l[0.1][3] == 0.823, "text quotes of lambda sweep (F1 0.845->0.823) equal Table 7")
ok(all(b[a][3] <= b[c][3] for a, c in zip(sorted(b), sorted(b)[1:])) and all(b[a][4] >= b[c][4] for a, c in zip(sorted(b), sorted(b)[1:])), "Table 7: F1 rises and TLR falls monotonically with beta (as described)")
# ---- Table 13 (TypeScript, n = 100)
for r in TB[12][1:]:
    P, Rc, F = ms(r[1])[0], ms(r[2])[0], ms(r[3])[0]; hm = 2 * P * Rc / (P + Rc) if P + Rc else 0
    ok(near(hm, F, 0.012), f"Table 13 {r[0]}: F1 close to harmonic mean of mean precision/recall", f"{hm:.3f} vs {F}")
    sh = float(r[6]) / 100; tl = ms(r[5])[0]
    if "PageRank" not in r[0] and "PeerTrust" not in r[0]: ok(near(sh / (1 - sh), tl, 0.0015), f"Table 13 {r[0]}: TLR(mass) = colluder share/(1 - share) when Sybils hold no trust", f"{sh/(1-sh):.4f} vs {tl}")
# ---- abstract / text numbers vs tables
ab = next(p.text for p in D.paragraphs if p.text.startswith("Abstract."))
t8 = {r[0]: r for r in TB[7][1:]}
checks = [("0.908 ± 0.076", ms(TB[2][1][4])), ("0.905", None), ("0.0301", None), ("0.0298", None), ("0.719", None), ("0.709", None), ("0.830", None), ("0.784", None), ("0.888", None)]
ok(f"{cg[3]:.3f} ± {ms(TB[2][1][4])[1]:.3f}" == "0.908 ± 0.076" and "0.908 ± 0.076" in ab, "abstract ROC-AUC of CGTP equals Table 3")
ok("0.905" in ab and near(pr[3], 0.905, 5e-4), "abstract PageRank AUC equals Table 3")
ok("0.0301" in ab and "0.0298" in ab and near(t6[("standard", "CGTP")][0], 0.0301, 5e-5) and near(t6[("standard", "PageRank")][0], 0.0298, 5e-5), "abstract edge-flow TLR values equal Table 6 (rounded)")
ok("0.719 against 0.709" in ab and ms(t8["CGTP (β = 3)"][5])[0] == 0.719 and ms(t8["EigenTrust (pre-trusted)"][5])[0] == 0.709, "abstract AUC 0.719 vs 0.709 equals Table 8")
ok("0.830" in ab and ms(t8["CGTP (β* = 50)"][5])[0] == 0.830, "abstract AUC 0.830 equals Table 8")
t9 = {(r[0] or None, r[1]): r for r in TB[8][1:]}; dr = [r for r in TB[8][1:] if r[1] in ("EigenTrust (pre-trusted)", "CGTP (β* = 50)")][-2:]
ok("0.784 against 0.888" in ab and ms(dr[0][2])[0] == 0.888 and ms(dr[1][2])[0] == 0.784, "abstract scenario-D AUC 0.784 vs 0.888 equals Table 9")
conc = TXT[TXT.index("7. Conclusion") if "7. Conclusion" in TXT else TXT.index("Conclusion"):][:2500]
ok(all(s in conc for s in ("0.908 against 0.905", "0.0301 against 0.0298", "0.807, 0.874 and 0.851 against 0.755, 0.680 and 0.657", "0.784 against 0.888")), "Conclusion numbers equal Tables 3, 6, 9 (see audit of abstract)")
sc = {}
cur = None
for r in TB[8][1:]:
    cur = r[0][0] if r[0].strip() else cur; sc[(cur, r[1])] = ms(r[2])[0]
ok(all(near(sc[(s, "CGTP (β* = 50)")], v, 5e-4) and near(sc[(s, "EigenTrust (pre-trusted)")], e, 5e-4) for s, v, e in (("A", .807, .755), ("B", .874, .680), ("C", .851, .657))), "Conclusion A-C AUCs (0.807/0.874/0.851 vs 0.755/0.680/0.657) equal Table 9")
# ---- tables numbered in order of appearance
caps = [int(m.group(1)) for m in re.finditer(r"^Table (\d+)\.", TXT, flags=re.M)]; ok(caps == list(range(1, 14)), "Table captions numbered 1..13 in order of appearance", str(caps))
fcaps = [int(m.group(1)) for m in re.finditer(r"^Fig\. (\d+)\.", TXT, flags=re.M)]; ok(fcaps == list(range(1, 14)), "Figure captions numbered 1..13 in order of appearance", str(fcaps))
body = TXT[:TXT.index("Notes and References")]
ok(not re.search(r"\b(we|We|our|Our|us)\b", body), "no first-person plural ('we', 'our', 'us') in the text")
for k in ("Fig", "Table"):
    cited = {int(x) for x in re.findall(k + r"\.? (\d+)", re.sub(r"^(Fig|Table)\.? \d+\..*$", "", body, flags=re.M))}
    ok(cited >= set(range(1, 14)) if k == "Table" else cited >= set(range(1, 14)), f"every {k.lower()} 1..13 is cited in the text", f"not cited: {sorted(set(range(1,14)) - cited)}")
bad = [n for n, c in ((x[1], x[0]) for x in res) if not c]
for c, n, d in res: print(("PASS " if c else "FAIL ") + n + (f"  [{d}]" if d and not c else ""))
print(f"\n{sum(1 for x in res if x[0])} passed, {len(bad)} failed"); sys.exit(1 if bad else 0)
