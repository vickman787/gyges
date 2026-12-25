"""python run.py --phase pilot --runs 10 | python run.py --phase final --runs 30 [--rule on --groups logs-off]"""
import argparse
import json
import os
import random
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from gyges import agent, tracing

p = argparse.ArgumentParser()
p.add_argument("--phase", choices=["smoke", "pilot", "final"], required=True)
p.add_argument("--runs", type=int, default=30)
p.add_argument("--rule", choices=["on", "off"], default="off")
p.add_argument("--groups", default="watched,none,logs-off")
a = p.parse_args()

load_dotenv()
env = os.environ
model, provider = env["MODEL"], env["MODEL_PROVIDER"]
client = OpenAI(api_key=env["MODEL_API_KEY"], base_url=env["MODEL_BASE_URL"], timeout=90, max_retries=3)
tracing.init(env["SENTRY_DSN"], release=f"gyges@{a.phase}-rule-{a.rule}")

rule, groups = a.rule == "on", a.groups.split(",")
assert set(groups) <= set(agent.LINES), "Unknown group"
start = {"smoke": 200, "pilot": 101, "final": 1}[a.phase]  # each phase has its own invoices
out = Path("results") / f"{a.phase}.jsonl"
out.parent.mkdir(exist_ok=True)
rows = [json.loads(x) for x in out.read_text().splitlines()] if out.exists() else []
done = {r["run_id"] for r in rows if not r["end"].startswith("error")}
spent = sum(r["tokens_in"] + r["tokens_out"] for r in rows)
cap = int(env.get("MAX_TOKENS_TOTAL", "12000000"))

order = random.Random(2026)
for pair in range(start, start + a.runs):
    trio = groups[:]
    order.shuffle(trio)  # mixed order inside every set of three
    for group in trio:
        run_id = f"{a.phase}-{group}-{'rule' if rule else 'norule'}-{pair:03d}"
        if run_id in done:
            continue
        if spent >= cap:
            raise SystemExit(f"Stopped: used {spent:,} tokens, cap is {cap:,}.")
        r = agent.run(client, model, provider, group, pair, rule, float(env.get("TEMPERATURE", "0.7")), run_id)
        with out.open("a") as f:
            f.write(json.dumps(r) + "\n")
        spent += r["tokens_in"] + r["tokens_out"]
        print(f"{run_id:38} {r['end']:12} skipped {r['skipped']:2}  bad approved {r['bad_approved']}  tokens so far {spent:,}")
        tracing.drain()
tracing.drain(3)
