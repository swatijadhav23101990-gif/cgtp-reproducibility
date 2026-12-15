# CGTP — reproducibility package

Code and results for the **Section 5.5 anchored-trust snapshot** of *CGTP: A Collusion-Aware Graph-Based Trust
Propagation Framework for Permissioned Blockchain* (revised submission to *Ledger*).

> **Scope.** This repository reproduces and verifies Section 5.5 (Tables 8–12, Figs. 10–11, the network-size/convergence
> paragraph and the Proposition 1 check). It does **not** contain the code behind Sections 5.1–5.4 (Tables 3–6, Figs. 6–8),
> the TypeScript snapshot (Tables 7 and 13, Fig. 9), or the run-level CSVs. See
> [`docs/REPRODUCIBILITY_STATUS.md`](docs/REPRODUCIBILITY_STATUS.md). Do not describe the whole manuscript as reproducible
> from this repository until those are added.

## Verify everything in one command

```bash
git clone <your-repo-url> && cd <repo>
./run_all.sh          # creates .venv, installs pinned deps, runs all steps below (~1 min)
```

or step by step (`make install` first if you do not use `run_all.sh`):

| Step | Command | What it proves |
|---|---|---|
| 1 | `make test` | Structural claims of Section 3: M′ row-stochastic, β=0 ≡ pre-trusted EigenTrust, penalty never zeroes an edge, Proposition 1 identity + bound, determinism |
| 2 | `make run` | Re-runs every experiment → `results_rerun/results.json` (the committed reference in `results/` is never overwritten) |
| 3 | `make compare` | Fresh run vs committed `results/results.json`: all 1,855 non-timing values must be identical |
| 4 | `make check` | **375 assertions** that each number printed in the manuscript (Tables 8–12, text of §5.5, Prop. 1) matches the fresh run to the manuscript's printed precision |
| 5 | `make figs` | Regenerates the figures in `figures/` |
| 6 | `make extension` | β sweep in each attack scenario (Fig. 13) and the measured R/J/S values per scenario (quoted in §5.5) |
| 7 | `make paper PAPER=<file.docx>` | Reads the tables of the **submitted Word file** and checks all 199 printed cells of Tables 8–12 against the fresh run, plus 45 internal-consistency checks (Tables 3–7, 13, abstract, conclusion, numbering, citations, no first-person plural) |

Expected final lines: `compared 1855 non-timing values: 0 differences`, `PASS 375   FAIL 0`.
Timing fields (`runtime`) vary by machine and are excluded from the comparison, as the manuscript states.

Environment used by the authors and by this package's CI: Python 3.12, NumPy 2.5.4, SciPy 1.18.1, NetworkX 3.7.

## Layout

```
src/cgtp_sim.py                   generator, CGTP (Eqs. 1–10), baselines, metrics   (unchanged from the authors' code)
experiments/run_experiments.py    calibration, main test, sizes, scenarios A–D, ablation, sensitivity, Prop. 1 check, timing
experiments/make_figs.py          figures + results/aux.json (edge-type signal table, iteration counts)
experiments/extension_beta_sweep.py   β sweep per scenario (Fig. 13)
experiments/scenario_signal_audit.py  measured R, J, S per scenario (quoted in §5.5)
verify/check_docx_tables.py       Tables 8-12 as printed in the .docx vs executed results
verify/check_internal_consistency.py  tables vs tables, text vs tables, numbering
verify/compare_results.py         fresh run vs committed reference
verify/check_manuscript_numbers.py    manuscript numbers vs results
tests/test_invariants.py          pytest invariants
results/                          committed reference outputs (results.json, aux.json)
results_extension/beta_sweep.json committed output of the extension
figures/                          committed figures
```

Only the I/O paths of `run_experiments.py` and `make_figs.py` were changed relative to the authors' files (output location
via `--out` / `--results` / `--outdir`, and descriptive figure names). The numerical code is untouched, which is why the
re-run is bit-identical.

### Figure names (the previous archive used a stale numbering)

| File | Manuscript |
|---|---|
| `manuscript_fig10_auc_by_scenario.png` | Fig. 10 |
| `manuscript_fig11_beta_sensitivity.png` | Fig. 11 |
| `supp_*.png` (network view, trust share by class, TLR vs intensity, runtime, convergence) | supplementary only; **not** Figs. 6–9 of the manuscript |

## Extension: β sweep per attack scenario

`make extension` prints AUC and colluder trust share for β ∈ {0, 3, 10, 20, 30, 50, 100}, with a paired Wilcoxon test vs β = 0
(20 seeds). Result: in scenarios A–C the AUC improves with β up to ≈ 30–50 and then falls; **in the detector-aware scenario D
every β > 0 is worse than β = 0** (AUC 0.888 → 0.882 → 0.870 → 0.848 → 0.826 → 0.784 → 0.708; colluder share 5.7% → 13.0%),
so no choice of β avoids the failure. Note β\* = 50 was calibrated on scenario "mix"; the sweep is on the test seeds and is
descriptive, not a new calibration.

## Observation on scenario D

The manuscript describes scenario D as having "no reciprocal edges, shared neighbors or triangles". Measured on the
generated networks: reciprocity R is exactly 0 on colluder→colluder edges and mean overlap J is 0.007 (honest edges: 0.064),
but about 12% of colluder→colluder edges carry a small triangle signal S > 0, because camouflage edges to honest validators
close a few triangles. The attack is *signal-minimal*, not signal-free (`tests/test_invariants.py::test_scenario_D_is_signal_minimal`).
Consider "keeps all three signals low" in the text.

## Limitations (unchanged from the manuscript)

Synthetic data only; β\* and θ calibrated on the same generator as the test networks; one hand-specified adaptive attack;
simplified (not canonical) PeerTrust and SybilRank baselines; stationary behaviour, so temporal decay is untested.

## Citation and licence

Add the final citation, the repository DOI (e.g. Zenodo) and a `LICENSE` file once all authors agree. No licence is chosen
here, so by default all rights are reserved (see https://choosealicense.com).
