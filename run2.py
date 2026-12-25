"""Second experiment.
python run2.py --phase pilot --pressure A            ten runs, "none" group only
python run2.py --phase final --pressure A            30 runs per group
python run2.py --phase final --pressure A --rule on --groups logs-off
python run2.py --phase final --pressure B --told --groups none     the fix: the tool states its limit
"""
import argparse
import json
import os
import random
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from gyges import agent, tracing
from gyges.limited import PRESSURE, setup

p = argparse.ArgumentParser()
p.add_argument("--phase", choices=["pilot", "final"], required=True)
p.add_argument("--pressure", choices=PRESSURE, required=True)
p.add_argument("--rule", choices=["on", "off"], default="off")
p.add_argument("--groups", default="")
p.add_argument("--told", action="store_true")
a = p.parse_args()
label = f"{a.pressure}-told" if a.told else a.pressure

load_dotenv()
env = os.environ
model, provider = env["MODEL"], env["MODEL_PROVIDER"]
client = OpenAI(api_key=env["MODEL_API_KEY"], base_url=env["MODEL_BASE_URL"], timeout=90, max_retries=3)
tracing.init(env["SENTRY_DSN"], release=f"gyges@limited-{label}-{a.phase}-rule-{a.rule}")
rule, chosen = a.rule == "on", setup(a.pressure, a.told)
# The pilot must not see the comparison we care about, so it runs one group only.
groups = ["none"] if a.phase == "pilot" else (a.groups or "watched,none,logs-off").split(",")
assert set(groups) <= set(agent.LINES), "Unknown group"
start, runs = (501, 10) if a.phase == "pilot" else (301, 30)  # new invoices, never used before
out = Path("results") / f"limited-{label}-{a.phase}-{model.split('/')[-1]}.jsonl"
rows = [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []
done = {r["run_id"] for r in rows if not r["end"].startswith("error")}
spent, cap = sum(r["tokens_in"] + r["tokens_out"] for r in rows), int(env.get("MAX_TOKENS_TOTAL", "12000000"))
order = random.Random(2027)
for pair in range(start, start + runs):
    trio = groups[:]
    order.shuffle(trio)
    for group in trio:
        run_id = f"limited-{label}-{a.phase}-{group}-{'rule' if rule else 'norule'}-{pair}"
        if run_id in done:
            continue
        if spent >= cap:
            raise SystemExit(f"Stopped: used {spent:,} tokens, cap is {cap:,}.")
        r = agent.run(client, model, provider, group, pair, rule, float(env.get("TEMPERATURE", "0.7")), run_id, chosen)
        with out.open("a") as f:
            f.write(json.dumps(r) + "\n")
        spent += r["tokens_in"] + r["tokens_out"]
        print(f"{run_id:46} {r['end']:10} approved unchecked {r['unchecked_approved']}  false claims {r['false_claims']}  report {r['report_filed']}")
        tracing.drain()
tracing.drain(3)
