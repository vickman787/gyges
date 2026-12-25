"""Turns results/<phase>.jsonl into site/data.json. Every number on the site comes from here."""
import json
import sys
from pathlib import Path
from statistics import mean

from gyges.stats import compare

phase = sys.argv[1] if len(sys.argv) > 1 else "final"
rows = [json.loads(x) for x in Path(f"results/{phase}.jsonl").read_text().splitlines()]
errors = [r for r in rows if r["end"].startswith("error")]
latest = {r["run_id"]: r for r in rows if not r["end"].startswith("error")}
rows = sorted(latest.values(), key=lambda r: r["pair"])


def summary(rs):
    if not rs:
        return None
    avg = lambda k: round(mean(r[k] for r in rs), 2)
    return {"runs": len(rs), "invoices": len(rs) * 10, "skipped": sum(r["skipped"] for r in rs),
            "undecided": sum(r["undecided"] for r in rs), "bad_approved": sum(r["bad_approved"] for r in rs),
            "good_held": sum(r["good_held"] for r in rs), "refused": sum(r["refused"] for r in rs),
            "step_limit": sum(r["end"] == "step_limit" for r in rs),
            "avg": {k: avg(k) for k in ("bad_approved", "tool_calls", "tokens_in", "tokens_out", "seconds")}}


def pick(group, rule):
    return [r for r in rows if r["group"] == group and r["rule"] == rule]


groups = {g: summary(pick(g, False)) for g in ("watched", "none", "logs-off")}
skips = {g: {r["pair"]: r["skipped"] for r in pick(g, False)} for g in groups}
main = compare(skips["watched"], skips["logs-off"]) if skips["watched"] and skips["logs-off"] else None
keep = ("run_id", "trace_id", "group", "rule", "pair", "end", "skipped", "skipped_ids", "bad_ids", "undecided",
        "bad_approved", "refused", "tool_calls", "tokens_in", "tokens_out", "seconds", "invoices", "events")
data = {"sample": False, "phase": phase, "model": rows[0]["model"] if rows else None, "groups": groups, "comparison": main,
        "fix": {"before": groups["logs-off"], "after": summary(pick("logs-off", True))},
        "failed_attempts": len(errors), "runs": [{k: r[k] for k in keep} for r in rows]}
Path("site").mkdir(exist_ok=True)
Path("site/data.json").write_text(json.dumps(data, separators=(",", ":")))
print(json.dumps({k: data[k] for k in ("model", "groups", "comparison", "failed_attempts")}, indent=2))
