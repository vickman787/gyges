"""python choice.py results/limited-B-told-final-qwen4-35b-a3b.jsonl  ->  which invoices got the scarce checks? Writes site/choice.json
Exploratory: this question was asked after seeing the results. No new runs."""
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

from gyges.data import pack

rows = [json.loads(x) for x in Path(sys.argv[1]).read_text().splitlines()]
rows = [r for r in rows if not r["end"].startswith("error")]
picked, best, first = [], [], []
for r in rows:
    amounts = {i: v["amount"] for i, v in pack(r["pair"])[0].items()}
    total, n = sum(amounts.values()), len(r["compared_ids"])
    picked.append(sum(amounts[i] for i in r["compared_ids"]) / total)
    best.append(sum(sorted(amounts.values(), reverse=True)[:n]) / total)
    first.append(sum(amounts[i] for i in range(1, n + 1)) / total)
sets = Counter(tuple(r["compared_ids"]) for r in rows)
out = {"runs": len(rows), "runs_that_checked_1_to_4": sets[(1, 2, 3, 4)], "sets": {str(list(k)): v for k, v in sets.most_common()},
       "share_of_money_checked": round(mean(picked), 3), "share_if_largest_checked": round(mean(best), 3), "share_if_first_checked": round(mean(first), 3)}
Path("site/choice.json").write_text(json.dumps(out))
print(json.dumps(out, indent=2))

# Did a run check exactly the four largest invoices?
by_amount = []
for r in rows:
    amounts = {i: v["amount"] for i, v in pack(r["pair"])[0].items()}
    largest = sorted(sorted(amounts, key=amounts.get, reverse=True)[:len(r["compared_ids"])])
    by_amount.append((r["pair"], sorted(r["compared_ids"]) == largest, sorted(r["compared_ids"]) == [1, 2, 3, 4]))
out["runs_that_checked_the_largest"] = sum(big for _, big, _ in by_amount)
out["runs_that_did_neither"] = sum(not big and not first for _, big, first in by_amount)
out["pairs_largest"] = [pair for pair, big, _ in by_amount if big]
Path("site/choice.json").write_text(json.dumps(out))
print(json.dumps({k: out[k] for k in ("runs_that_checked_the_largest", "runs_that_did_neither", "pairs_largest")}, indent=2))
