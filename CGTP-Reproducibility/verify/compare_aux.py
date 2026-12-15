"""Compare aux.json (edge-signal table, iteration counts) with a tolerance: results from different CPUs may differ in the last floating-point digit."""
import json, sys
ref = json.load(open(sys.argv[1], encoding="utf-8")); new = json.load(open(sys.argv[2], encoding="utf-8")); worst = 0.0; bad = []
for k in ref["phi"]:
    for i, (a, b) in enumerate(zip(ref["phi"][k], new["phi"][k])):
        rel = abs(a - b) / max(abs(a), 1e-12) if a else abs(b); worst = max(worst, rel)
        if rel > 1e-9: bad.append((k, i, a, b))
if ref["conv"] != new["conv"]: bad.append(("conv", ref["conv"], new["conv"]))
print(f"aux.json: max relative difference {worst:.1e}; iteration counts {'identical' if ref['conv']==new['conv'] else 'DIFFER'}; {len(bad)} problems")
sys.exit(1 if bad else 0)
