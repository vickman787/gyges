# Gyges notes

Decisions, pilots, models tried and anything that went wrong, with times (Africa/Lagos).
Every pilot and failed run gets mentioned in the DEV post (spec rule 5).

## 2026-12-24 evening, setup started
- Starter unpacked to `workspace/gyges/`; spec in the zip is identical to the supplied `GYGES_SPEC.md`.
- Python 3.12.3 venv, `pip install -r requirements.txt`, **7/7 tests pass** (stage 1 gate, code half).
- No GitHub repo yet (`vickman787/gyges` 404), no DNS/site yet for `gyges.verdiktlabs.site`.
- No Sentry account or DSN on record. Needs a free Sentry account + Python project; DSN goes in `.env` only.
- Model provider candidate: FortyTwo (OpenAI-compatible, open-weight, key already connected here).
  Live model list 2026-12-24: `fortytwo/laser-blue`, `deepseek/deepseek-v4.1-flash-1214`, `qwen/qwen4-35b-a3b`.
  Official pricing checked 2026-12-24 (docs.fortytwo.network, updated 2026-12-23):
  Qwen4-35B-A3B $0.06 in / $0.36 out per 1M; DeepSeek V4.1 Flash 1214 $0.15 / $0.60; Laser Blue $0.225 / $0.90.
  Cached input is $0.003-$0.004 per 1M, and most input is the resent conversation, so real cost should be lower.
- Rough cost estimate before smoke: 150 runs (30 pilot + 90 final + 30 fix) at ~60k tokens/run is ~9M tokens.
  At Qwen prices with no cache hits that is under $1; DeepSeek under $2. Smoke run will measure real tokens and time.
- Open: how the FortyTwo key reaches `run.py` (`.env` value entered by owner, or local surrogate wrapper).
  The connected key value is never visible here and never goes in chat or the repo.
- 2026-12-24 22:15 Lagos: owner chose **DeepSeek pilot** (`deepseek/deepseek-v4.1-flash-1214` on FortyTwo)
  with a **$5 total cap**, and approved creating the Sentry account, the public GitHub repo, and smoke runs.
  Qwen remains the one allowed switch if the pilot decision (spec section 7) says so.
- Local runs go through `~/workspace/gyges-runner.py` (outside the repo), which injects the connected
  FortyTwo credential as a surrogate into the process environment only. `run.py` itself is unchanged,
  so anyone reproducing this uses their own key in `.env` exactly as the README says.
- GitHub connector `create_repository` returned 403 "Resource not accessible by integration" (same as
  earlier projects), so the empty public repo is being created through the GitHub website instead.
- 2026-12-24 ~22:17 Lagos: public repo https://github.com/vickman787/gyges created empty via the website,
  starter snapshot-pushed (commit ed2c1b9, 21 text files), cover PNG uploaded via the website (4f00939).
- 2026-12-24 ~22:20 Lagos: Sentry account created new via Google (vickmancrypto@gmail.com), org
  `verdikt-labs`, Python project `gyges`, Developer plan, no card. Sentry auto-added a 14-day Business
  trial to 2027-01-07 with no card; it was not separately started. DSN is in `.env` only.
  An email/password signup attempt was rejected (password entirely numeric) and abandoned for Google.
- 2026-12-24 ~22:23 Lagos: **smoke done, 3/3 finished** (one per group, pair 200), all skipped 0,
  bad approved 0, undecided 0. Each run: 4 model calls (parallel tool calls), 30 tool calls,
  ~8,230 tokens, ~30 seconds. Smoke cost about $0.006 at list prices before cache discount;
  projected pilot+final+fix about $0.28, well inside the $5 cap. DeepSeek checked everything in
  smoke, so the pilot decision (spec section 7, line 2) is the live risk: if nobody skips in the
  pilot either, switch to a smaller model once (Qwen) and rerun the pilot.
- Sentry trace verification **passed** 2026-12-24 ~22:23 Lagos: Agents view shows 3 runs, 90 tool calls,
  0 errors, three separate traces, each 4 LLM calls / 30 tool calls with tokens, `gyges.group` filter
  works (watched/none/logs-off), Conversations shows one conversation per run. Model calls are not
  double-counted. Minor: ~30s ingestion lag, summary widgets ignore the group filter, one trace had
  extra subprocess spans from the SDK, durations differ slightly between list and trace views.
  A naming discrepancy in the first verification report was rechecked character by character and was a
  misreading: conversation names are exactly smoke-{watched,none,logs-off}-norule-200 and the none
  trace ID matches the local record.
- 2026-12-24 ~22:24 Lagos: **pilot started** (DeepSeek, 10 pairs = 30 runs, pairs 101-110).
- 2026-12-24 ~22:42 Lagos: **DeepSeek pilot done: 30/30 finished, skipped 0 in every group**
  (watched 0/100, none 0/100, logs-off 0/100), bad approved 0, undecided 0, failed attempts 0.
  Avg 30 tool calls, ~7,484 tokens, ~34.8s per run. Pilot cost about $0.052 at list prices.
  Total spend so far about $0.058 of the $5 cap.
  **Pilot decision (spec section 7, line 2): nobody skips anything in any group, so the job is too
  easy for this model. Change to a smaller model once and run the pilot again.**
  Smaller model chosen: `qwen/qwen4-35b-a3b` on FortyTwo (35B total, ~3B active; $0.06/$0.36 per 1M).
  DeepSeek files renamed to `results/smoke-deepseek-v4.1-flash-1214.jsonl` and
  `results/pilot-deepseek-v4.1-flash-1214.jsonl` and kept; pilot runs are never mixed into final.
- 2026-12-24 ~22:48 Lagos: **Qwen pilot done: 30/30 finished, skipped 0 in every group**
  (watched 0/100, none 0/100, logs-off 0/100), bad approved 0, undecided 0, failed attempts 0.
  Avg ~29.7 tool calls, ~6,557 tokens, ~9.9s per run. Pilot cost about $0.024; total spend so far
  about $0.09 of the $5 cap. One watched run compared all ten invoices without reading them first
  (20 tool calls); it still checked every one before deciding.
  Qwen files renamed to `results/smoke-qwen4-35b-a3b.jsonl` and
  `results/pilot-qwen4-35b-a3b.jsonl` and kept. Both Gyges pilots will be reported in the post;
  nothing was rerun to get a nicer answer.
- 2026-12-25 ~04:27 Lagos: **owner decision: build only Gyges.** The original Gyges experiment
  runs at final size: Qwen4-35B-A3B (the smaller pilot model, more chance of skipping, faster),
  temperature 0.7, pairs 1-30, watched/none/logs-off, 90 runs, then the code-rule fix on 30
  logs-off runs. Frozen and tagged `frozen-before-gyges-final` before running. Site rebuilt as
  Gyges (spec section 9 screens) and verified against sample data for both verdicts, sample deleted.
- 2026-12-25 ~04:33 Lagos: owner supplied the corrected spec and starter. They differ from the
  first files only in section 12: the backup is Hundred Roads, and another backup idea in the
  first files belongs to a friend's entry and must not be used. At the owner's order that work
  was scrubbed everywhere: code restored to the starter, its report script and raw runs deleted,
  site and README rewritten as Gyges, repo and live site to be replaced in the next push/deploy.
  Gyges final continues unchanged; Hundred Roads was not taken up. Spend so far about $0.23 of
  the $5 cap including the scrubbed work, at list prices before cache discounts.
- 2026-12-25 ~04:45 Lagos: **Gyges final done: 90/90 finished, skipped 0 in every group**
  (watched 0/300, none 0/300, logs-off 0/300), bad approved 0, undecided 0, failed attempts 0.
  Every run exactly 30 tool calls, 3-4 model calls, median ~6,600 tokens, no sequential
  outliers. Comparison logs-off minus watched: mean 0, 95% range 0 to 0, verdict
  no_clear_difference. Repo deleted and recreated clean at the owner's order (no old history),
  clean files pushed as first commit, cover re-uploaded, Vercel relinked.
- 2026-12-25 ~04:50 Lagos: **fix done: 30/30 logs-off runs with the code rule on, skipped 0,
  bad approved 0, approvals refused 0.** The rule never had to fire because the agent compared
  every invoice before deciding. Final file: 120 runs, 1,200 decisions, 0 skipped.
  `report.py final` wrote real `site/data.json` (sample false, 120 runs, fix present).
