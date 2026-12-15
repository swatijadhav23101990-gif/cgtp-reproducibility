# Claims verification: manuscript vs. executed experiments

> **Status update.** The wording items of section 2 were corrected in the final manuscript (`CGTP_Ledger_FINAL_clean.docx`); section 4 (no code for §§5.1–5.4, 5.6) remains open and is covered only by the internal-consistency audit (`make paper`).

Evidence base: (1) the authors' reference `results/`, (2) a fresh run in a separate sandbox, (3) the GitHub Actions run
(run #1, Ubuntu runner, artifact `rerun-outputs`). Manuscript: `CGTP_Ledger_1.docx` (text identical to the previous version).
Environment in all three: Python 3.12, NumPy 2.5.4, SciPy 1.18.1, NetworkX 3.7.

## 1. Reproduction status

| Check | Result |
|---|---|
| GitHub run vs authors' `results.json` (non-timing values) | **1,855 / 1,855 identical** |
| GitHub run vs authors' `aux.json` | identical except one value in the last floating-point digit (relative 1.8e-16); iteration counts identical |
| Numbers printed in the manuscript (Tables 8–12, §5.5 text, Prop. 1, iterations) vs GitHub results | **375 / 375 match** at the printed precision |
| Prose claims (direction, range, "monotone", "within one SD") | **28 pass, 0 contradicted, 3–6 wording warnings** (below) |
| Structural claims of §3 (row-stochastic M′, β=0 ≡ EigenTrust, Prop. 1 identity) | 26 tests pass |

"A complete re-run reproduces all non-timing results exactly" is therefore **true for `results.json`**; for `aux.json` write
"to floating-point precision".

## 2. Verified, but the wording should change

| # | Manuscript says | Executed result | Suggested fix |
|---|---|---|---|
| 1 | Discussion: CGTP gives "at most a small gain… (**none** in Section 5.5)" | β=3: ΔAUC = +0.011, paired p < 0.001 (§5.5 itself says "detectable but negligible"); F1 difference n.s. | "negligible (ΔAUC +0.011, F1 unchanged)" |
| 2 | Abstract: β=50 improves ranking "at the cost of higher trust leakage" | TLR_w higher (0.074 vs 0.044) **but** TLR_m lower (0.076 vs 0.110) | "higher trust-weighted edge-flow leakage (TLR_w)" |
| 3 | "useful range of β is about… 20 to 100" | True on the calibration scenario (AUC 0.760→0.768 vs 0.685 at β=0). On test seeds, β=100 is **not** better than β=0 in scenario A (p=0.41); in scenario D **every** β>0 is worse (AUC 0.888→0.708) | Restrict to "on the calibration scenario"; cite scenario D |
| 4 | Penalty factors differ "by about 15 percentage points" at β=3 | 13.9 pp | "about 14" |
| 5 | SybilRank AUC "stays at 0.994" over sizes | 0.986, 0.986, 0.988, 0.994 | "0.986–0.994" |
| 6 | Scenario D has "no reciprocal edges, shared neighbors or triangles" | R = 0 exactly; mean J 0.007 (honest 0.064); **12%** of colluder→colluder edges have S > 0 (camouflage edges close triangles) | "keeps all three signals low" |
| 7 | Setup/threat model: each colluder gets 3 inbound and 3 outbound honest endorsements | True for A–C and mix. In **D** only the 2 targets have outbound camouflage; the 8 feeders have none | State the D exception |
| 8 | Setup lists Sybil edges as Sybil↔Sybil and (C) Sybil→3 colluders | Code also adds honest→Sybil "attack edges" (p = 0.2 per Sybil, rating 0.5; 2–3 per network) and, in D, Sybil→one target | Add both; relevant to the "Sybils get no inbound trust" argument |
| 9 | Runtimes 1.65 / 1.79 / 2.64 / 4.49 ms; EigenTrust 0.51 ms at n=500 | GitHub runner: 1.97 / 3.56 / 5.14 / 7.30 ms; EigenTrust 1.36 ms. CGTP/EigenTrust ratio 5.2× (text) vs 3.8× | Already called "indicative"; report a range or the ratio and the machine |

## 3. Verified exactly (no change needed)

Table 8 (all 7 columns, 6 methods), Table 9 (4 scenarios × 4 methods: AUC, colluder share, TLR_w), Table 10 (8 variants),
Table 11 (5 edge types + both penalty factors), Table 12 (λ, α, weight sweeps), β* = 50 as calibration argmax, AUC at β=0 (0.685)
and β*=50 (0.800), TLR_w monotone 0.050→0.134, transfer FPR 6.4%, no-attacker FPR 0.5%, Sybil share 0.1%/0.3%, colluder share
9.9%→6.8%, all quoted Wilcoxon/Holm outcomes, size-scaling AUC (0.816→0.875) and SybilRank F1 (0.857→0.166), iteration counts
30/25/27/17, Prop. 1 (identity ≤1.9e-12, bound holds, 45/41/18%), TLR_m 0.110/0.106/0.076.

## 4. NOT verifiable from the repository (no code or data supplied)

All headline numbers of the **abstract** sit here: ROC-AUC 0.908 ± 0.076, PageRank 0.905, edge-flow TLR 0.0301 vs 0.0298;
also Tables 3–7 and 13, Figs. 6–9, honest FPR 0.430 ± 0.043, the 3.0% vs 17.5% weight statistic, pooled confusion counts, and
§5.6 (TypeScript: F1 0.487 vs 0.435, etc.). The Data Availability statement says these files are "provided in the same
supplementary archive"; they are not in this repository. Either add them (then extend `make check`) or correct the statement.
It also says "A public repository URL is not given": a URL now exists and can be added.

## 5. Scope caveats that the executed results support

* β*, θ and the generator are shared between calibration and test (disclosed).
* Statistical tests use 20 seeds; with 20 pairs the smallest attainable Wilcoxon p is ~1.9e-6, so tiny p-values mean "same direction on all 20 networks".
* Scenario D is one hand-built structure; the β sweep shows it defeats the penalty at every β, which is stronger than "can be evaded".
