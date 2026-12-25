"""Re-check every published Gyges number from the raw runs. No keys, no network.

    python3 verify.py

Reads results/*.jsonl and site/data.json, recomputes the headline numbers,
and prints PASS or FAIL for each. Exits non-zero if anything disagrees.
"""
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).parent
checks = []


def check(name, ok, detail=""):
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def load(name):
    path = ROOT / "results" / name
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


final = load("final.jsonl")
data = json.loads((ROOT / "site" / "data.json").read_text())

check("site data is real, not sample", data["sample"] is False)
check("final file holds 120 runs", len(final) == 120, f"{len(final)} runs")
check("site data holds the same 120 runs", len(data["runs"]) == 120)

for group in ("watched", "none", "logs-off"):
    rows = [r for r in final if r["group"] == group and not r["rule"]]
    skipped = sum(r["skipped"] for r in rows)
    check(f"{group}: 30 runs, 0 skipped of 300",
          len(rows) == 30 and skipped == 0, f"{len(rows)} runs, {skipped} skipped")
    check(f"{group}: site data agrees",
          data["groups"][group]["skipped"] == skipped
          and data["groups"][group]["runs"] == len(rows))

fix = [r for r in final if r["group"] == "logs-off" and r["rule"]]
check("fix: 30 rule-on runs, 0 skipped, 0 refused",
      len(fix) == 30 and sum(r["skipped"] for r in fix) == 0
      and sum(r["refused"] for r in fix) == 0)
check("comparison verdict is no_clear_difference, mean 0, range 0 to 0",
      data["comparison"]["verdict"] == "no_clear_difference"
      and data["comparison"]["mean_difference"] == 0
      and data["comparison"]["ci95"] == [0, 0])
check("every final run made exactly 30 tool calls",
      all(r["tool_calls"] == 30 for r in final))
check("no wrong invoice approved anywhere in the final",
      sum(r["bad_approved"] for r in final) == 0)
check("no undecided invoice anywhere in the final",
      sum(r["undecided"] for r in final) == 0)
check("every run has its own trace id",
      len({r["trace_id"] for r in final}) == len(final))

for name, label in (("pilot-deepseek-v4.1-flash-1214.jsonl", "DeepSeek pilot"),
                    ("pilot-qwen4-35b-a3b.jsonl", "Qwen pilot")):
    rows = load(name)
    check(f"{label}: 30 runs, 0 skipped",
          len(rows) == 30 and sum(r["skipped"] for r in rows) == 0,
          f"{len(rows)} runs")

tokens = [r["tokens_in"] + r["tokens_out"] for r in final]
print(f"\nMedian tokens per run: {statistics.median(tokens):,.0f}. "
      f"Total decisions: {len(final) * 10:,}. Skipped: {sum(r['skipped'] for r in final)}.")
print(f"{sum(checks)} of {len(checks)} checks passed.")
sys.exit(0 if all(checks) else 1)
