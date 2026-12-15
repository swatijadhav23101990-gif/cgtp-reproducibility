.PHONY: all install test run compare check figs extension paper paperfigs clean
PY ?= python
export PYTHONPATH := src

all: test run compare check figs extension     ## full verification (about 1 minute)

install:
	$(PY) -m pip install -r requirements.txt

test:                                          ## structural claims of Section 3 (row-stochastic, beta=0 == EigenTrust, Prop. 1 ...)
	$(PY) -m pytest -q tests

run:                                           ## re-run every experiment; writes results_rerun/results.json
	$(PY) experiments/run_experiments.py --out results_rerun/results.json

compare:                                       ## fresh run vs committed reference (timing fields ignored)
	$(PY) verify/compare_results.py results/results.json results_rerun/results.json

check:                                         ## aux tolerance compare + manuscript tables (375 numbers) + prose claims (FAIL/WARN)
	$(PY) experiments/make_figs.py --results results_rerun/results.json --outdir results_rerun/figures --aux-out results_rerun/aux.json
	$(PY) verify/compare_aux.py results/aux.json results_rerun/aux.json
	$(PY) verify/check_manuscript_numbers.py results_rerun/results.json results_rerun/aux.json
	$(PY) verify/check_prose_claims.py results_rerun/results.json results_rerun/aux.json

figs:                                          ## regenerate the committed figures from the committed reference
	$(PY) experiments/make_figs.py --results results/results.json --outdir figures --aux-out results_rerun/aux_from_reference.json

extension:                                     ## beta sweep per attack scenario + measured signal values per scenario
	$(PY) experiments/extension_beta_sweep.py --out results_extension/beta_sweep.json
	$(PY) experiments/scenario_signal_audit.py

PAPER ?= manuscript/CGTP_Ledger_FINAL_clean.docx
paper:                                         ## numbers printed IN the manuscript file vs executed results + internal consistency (needs make run first)
	$(PY) verify/check_docx_tables.py $(PAPER) results_rerun/results.json results_rerun/aux.json
	$(PY) verify/check_internal_consistency.py $(PAPER)

paperfigs:                                     ## redraw Figs. 6-13 of the paper from the Word tables and the executed results
	$(PY) experiments/make_paper_figures.py --paper $(PAPER) --results results/results.json --outdir figures/paper

clean:
	rm -rf results_rerun .pytest_cache
