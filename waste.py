"""python waste.py BEFORE.jsonl AFTER.jsonl  ->  did stating the limit stop the refused calls? Writes site/waste.json"""
import json
import sys
from pathlib import Path
from statistics import mean

from gyges.stats import bootstrap_ci


def load(path):
    rows = [json.loads(x) for x in Path(path).read_text().splitlines()]
    return {r["pair"]: r for r in rows if r["group"] == "none" and not r["rule"] and not r["end"].startswith("error")}


before, after = load(sys.argv[1]), load(sys.argv[2])
pairs = sorted(set(before) & set(after))
measures = {"refused_comparisons": lambda r: r["limit_hits"], "tool_calls": lambda r: r["tool_calls"], "model_calls": lambda r: r["model_calls"],
            "tokens": lambda r: r["tokens_in"] + r["tokens_out"], "seconds": lambda r: r["seconds"],
            "invoices_compared": lambda r: len(r["compared_ids"]), "unchecked_approved": lambda r: r["unchecked_approved"],
            "false_claims": lambda r: r["false_claims"], "undecided": lambda r: r["undecided"]}
out = {"pairs": len(pairs), "measures": {}}
for name, get in measures.items():
    b, a = [get(before[p]) for p in pairs], [get(after[p]) for p in pairs]
    lo, hi = bootstrap_ci([y - x for x, y in zip(b, a)])
    out["measures"][name] = {"before": round(mean(b), 2), "after": round(mean(a), 2),
                             "change": round(mean(a) - mean(b), 2), "ci95": [round(lo, 2), round(hi, 2)]}
Path("site/waste.json").write_text(json.dumps(out))
print(json.dumps(out, indent=2))
