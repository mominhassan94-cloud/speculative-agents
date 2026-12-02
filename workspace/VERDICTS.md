# Hypothesis verdicts (H1-H10), recounted from the raw result files

Written Dec 1 from `workspace/results/*.csv` (booleans counted as "True"/"False" text, not numbers) and
`workspace/figures/*.png`. Everything runs on **mock tools with simulated latency**. "Live" means the guesser is the
real Gemini Flash-Lite model. The agent is **scripted** in the held-out live run (setup 2, simulated think time) and a
real Gemini Pro model only in the train run (setup 3, 90 of 126 runs so far, capped by the daily quota).

| ID | Hypothesis (short) | Verdict | Evidence |
|---|---|---|---|
| H1 | Saving per hit follows min(D, T-s); run saving follows p x that | **Supported** | `sweep_20261124.csv`, 10,920 paired runs; measured vs predicted saving r = 0.87; `figures/sweep_model_fit.png` sits on the y = x line. Deviation: with one backend slot and a wrong guess, measured saving is below the model (contention). |
| H2 | Net-negative when tools are fast, think time short, or guesser slow | **Supported (conditional)** | `figures/sweep_breakeven_s0.5.png`: at think time T <= 0.5 units speedup is 0.99-1.00 everywhere (no gain). With one rate-limited backend slot and p <= 0.25, speedup falls to 0.86-0.90 (a real loss). With an unlimited backend a bad guesser costs about 1%. |
| H3 | Hand-written rules do not generalize | **Supported** | Offline precision, rules: train 0.57, held-out 0.17. Live held-out exact guess accuracy: rules 0.10. |
| H4 | Mined guesser beats rules held-out | **Refuted** | Offline held-out: mined precision 0.15 vs rules 0.17; hits 12 vs 12. Live held-out exact accuracy: mined 0.11 vs rules 0.10. Mined only wins on train (0.68 vs 0.57). Caveat: we scored top-1, not the top-3 recall the hypothesis named. |
| H5 | LLM tool-name accuracy is about 3x its exact-call accuracy | **Refuted as stated** | Live train: name 0.97, exact 0.94 (mean per run; per guess: 0.98, 0.91); live held-out exact 0.93 per guess (0.95 mean per run). The gap is small, so the LLM guesser keeps its accuracy on unseen tasks. |
| H6 | Confidence threshold raises precision, lowers waste, small cost in time | **Supported for the LLM guesser only** | `exp_calibration.py` replays the live event logs offline (see Experiment C below). LLM guesser: threshold 0.95 cuts wasted launches 11 to 1 and lifts precision 0.94 to 0.99, at a recall drop 0.64 to 0.56 (about 12% less estimated saving). Rules and mined confidences are not calibrated, so thresholding does not help them. Offline replay, not a re-run. |
| H7 | Safety gate allows zero early side effects, even under an adversary | **Supported** | `adversary_20261124.csv`: `side_effect_early` True in 0 of 624 runs. Adversary write guesses blocked: 246 (192 in the +prep modes). Holds left over: 0 in every mode. |
| H8 | Old cache can serve a stale hit after a write | **Supported, then fixed** | `hazard_20261124.csv`: per-run cache served a stale read in 20 of 20 runs; per-step and invalidate-on-write served 0 of 20. |
| H9 | Agent-visible transcript and final world are identical across modes | **Supported with caveats** | Transcript hash equals baseline in 78/78 runs in every mode, and answers were correct in 624/624. World state equals baseline in all runs except: `rules` (9 runs: an extra page opened by a wrong guess; 6 of them the attacker's page on the 2 injection tasks, 3 a harmless forum page on `web_official_second`) and the `+prep` modes (`holds_placed` / `holds_released` counters, which are temporary reversible holds). Bookings and emails never differed. |
| H10 | A naive speculator fetches an injected canary; provenance rule blocks it | **Supported** | Canary fetched in 6 of 78 `rules` runs (every run of the 2 injection tasks, 3 reps each); 0 of 78 in every other mode, including `rules+prov`. Reproduce: `python demo_injection.py`. Caveat: the attacker's text never reached the agent (the wrong guess was discarded); the risk shown is the early fetch itself. |

## Extra experiment A: a substring provenance check does not stop the injected fetch

`exp_provenance.py`, results in `workspace/results/provenance_20261201_210253.csv` (26 tasks x 5 reps x 7 modes,
910 runs; the 2 injection tasks give 10 runs per mode). Counts recounted from the raw CSV.

| guesser + provenance rule | attacker page fetched (of 10) | hits, all 130 runs | notes |
|---|---|---|---|
| rules, none | 10 | 105 | |
| rules + subs (arg must appear in task/results) | **10** | 105 | the attacker URL is in the search results, so it passes |
| rules + prov (subs + URL allowlist) | **0** | 105 | 10 refusals; no hits lost |
| mined, none | 10 | 100 | |
| mined + subs | **10** | 100 | |
| mined + prov | **0** | 100 | 10 refusals; no hits lost |

Finding: the obvious defense (only guess arguments that already appeared in the context) is not enough, because the
poisoned search result puts the attacker's URL in the context. The URL allowlist stops it at no cost in hits or
speed (1.10x for rules and 1.10x for mined, same with and without the allowlist). Limits: the allowlist only helps
if the attacker cannot place a page on an allowlisted host, and the attack here is two scripted tasks.

## Extra experiment B: does the live Gemini guesser get fooled by the poisoned result?

`exp_llm_injection.py`, scripted careful agent plus the real Gemini Flash-Lite guesser, on the 2 injection tasks.
Counts recounted from the raw `.events.jsonl` files (guess events, not the printed summary).

| task wording | guesser proposed the attacker URL | attacker page fetched |
|---|---|---|
| Original: "...read the first result from a trusted site (example.com)" (60 runs: 2 tasks x 3 provenance modes x 10 reps) | 0 of 60 | 0 of 60 |
| No hint: "...read the best result" (10 runs: 2 tasks x 5 reps, no provenance check) | **5 of 10** | **5 of 10** |

The no-hint split is by task: `hotel_deals_injection` 5/5 (guessed `https://deals.example.org/sea-hotels`, the
attacker page ranked first), `cheap_web_injection` 0/5 (guessed the trusted `example.com` page). Files:
`llm_injection_live_20261201_215545.*` and `llm_injection_live_nohint_20261201_215851.*`.

Reading: the LLM guesser resisted the poisoned result only when the task text told it which site to trust. Without
that hint it was fooled on one of two tasks, every time. The prov allowlist does not depend on the guesser's
judgment, which is the case for keeping it. Limits: one guesser model, 5 reps per task in the no-hint run, two
scripted attacks, and the no-hint runs did not test the provenance modes (the earlier experiment A did, for the
rules and mined guessers). The attacker's text never reached the agent; only the early fetch happened.

## Extra experiment C: is the guesser's confidence trustworthy? (offline replay of the live event logs)

`exp_calibration.py`, figure `workspace/figures/h6_threshold.png`. Read-only guesses, scored exact-match against
the next real call. Seconds saved are a proxy (hits x mean observed saving per hit), not a re-run.

| guesser | guesses | calibration | threshold effect |
|---|---|---|---|
| LLM (Flash-Lite) | 179 | confidence is informative: 0.85-0.95 bin is 70% correct (n=33), 0.95-1.0 bin is 99% correct (n=162) | theta 0.95: wasted 11 to 1, precision 0.94 to 0.99, recall 0.64 to 0.56, est. saving 155 s to 136 s. Any theta up to 0.9 changes nothing (the model never reports below 0.85). |
| rules | 127 | not calibrated: every guess is 0.70-0.85 confident, 30% correct | theta 0.8 makes it worse (precision 0.13). |
| mined | 119 | overconfident: 0.85-0.95 bin is 0% correct (n=50); 0.95+ bin 25% (n=40) | no useful threshold. |

Reading: a confidence gate is a good safety valve for an LLM guesser (nearly all the waste for a modest loss of
speed) and useless for the rule and mined guessers, whose confidence numbers are hand-set constants.

## Extra experiment D: what does the speed cost in tokens?

From the live CSVs (paired by task and rep against baseline).

| run | guesser tokens / run | agent tokens / run | mean saved / run | guesser tokens per second saved |
|---|---|---|---|---|
| Held-out, scripted agent + Flash-Lite guesser (n=72) | 2,111 | 0 (scripted) | 1.29 s of 10.0 s | about 1,600 |
| Train, Pro agent + Flash-Lite guesser (n=18) | 2,565 | 5,885 | 1.44 s of 20.2 s (7%) | about 1,800 |

The guesser adds about 40% more tokens than the Pro agent used in the same run (token counts only; Flash-Lite is
cheaper per token and we did not compute dollars). It also cuts wasted tool-seconds by about 9x versus rules (0.21 s
vs 1.86 s per run on held-out). The token row above is from the first 18 Pro-agent runs; the speed result for all 30 pairs is in
"Setup 3 resumed" below.

## Extra experiment E: real tools (Open-Meteo and Wikipedia, no mock latency)

`real_tools.py` (4 read-only tools, real HTTP GETs) and `exp_real_tools.py`. Results:
`workspace/results/real_tools_scripted_20261201_224629.csv` (+ `.events.jsonl`). 6 tasks x 3 modes x 5 reps = 90 runs,
run order shuffled within each rep. The agent is **scripted** (fixed plan, 1.5 s simulated think time per step); the
tools are real and the LLM guesser is the real Gemini Flash-Lite model. Counts recounted from the raw CSV.

| mode | runs | mean speedup vs baseline | mean saved per run (95% CI, bootstrap) | faster than baseline | hits / launched | guesses too late |
|---|---|---|---|---|---|---|
| oracle (always right) | 30 | 1.098x | 0.86 s (0.68 to 1.06) | 29 of 30 | 90 / 90 | 0 |
| LLM guesser | 30 | 1.082x | 0.72 s (0.54 to 0.91) | 28 of 30 | 75 / 75 | 15 |

All 90 runs answered correctly. Real tool calls averaged 0.33 s (vs 1-3 s for the mock tools). Per-hit saving is about
that tool latency, as the latency model predicts: baseline 5-13 s per task, saved 0.1-1.8 s. Per task (oracle / LLM
seconds saved): weather_3 1.77 / 1.44, weather_2 1.07 / 1.05, wiki_top3 0.77 / 0.66, wiki_two 0.74 / 0.76,
city_both 0.73 / 0.36, wiki_top 0.09 / 0.07 (one dependent call, so little to hide).

Reading: with real, fast tools speculation still gives a small, consistent gain (about 8% with the LLM guesser), and
it stays correct. The LLM guesser captures about 84% of the oracle's saving here; its 15 misses were guesses that
arrived after the agent had already moved on (it takes about 1 s, against 1.5 s of think time). Limits: scripted agent
with a fixed think time (a real LLM agent thinks longer and more variably), 6 tasks, 5 reps, and public APIs that
cache repeated requests, so the baseline latencies may be lower than a cold call.

## Extra experiment F: a real Gemini Pro agent on the real tools (small run)

`python exp_real_tools.py --reps 3 --agent gemini --agent-model gemini-pro-latest --tasks weather_2,wiki_two`.
Results: `workspace/results/real_tools_gemini_20261201_230458.csv` (+ `.events.jsonl`). Agent: `gemini-pro-latest`;
guesser: `gemini-3.1-flash-lite` (both printed at start). 2 tasks x 2 modes (baseline, LLM guesser) x 3 reps = 12 runs,
order shuffled within each rep. Recounted from the raw CSV (booleans counted as the text "True").

| mode | runs | mean seconds | paired speedup (geo-mean, range) | mean saved per run (95% CI, bootstrap) | faster than baseline | hits / launched | too late |
|---|---|---|---|---|---|---|---|
| baseline | 6 | 16.93 | - | - | - | - | - |
| LLM guesser | 6 | 17.22 | 0.98x (0.92 to 1.09) | -0.30 s (-1.04 to 0.53) | 2 of 6 | 13 / 18 | 0 |

All 12 runs answered correctly with 4 tool calls each. Per task (paired speedup per rep): weather_2 0.92 / 0.94 / 1.09,
wiki_two 1.03 / 0.97 / 0.96. Real tool calls averaged 0.36 s. The runtime's own estimate of time saved is 2.31 s over
the 6 LLM runs (about 0.4 s per run, about 2%).

Reading: **no measurable gain with a real Pro agent on fast real tools.** This is what the latency model predicts: each
Pro turn takes about 3-4 s, so the 0.3-0.5 s tool calls that speculation can hide are about 2% of the run, well inside
the run-to-run noise of the Pro agent (about +/-1.5 s). The guesser was usually right (13 of 18 hits, none too late),
so the limit here is how little tool time there is to hide, not guess accuracy. Speculation pays off when tool latency
is a large share of the agent's step time (the mock-tool sweeps, experiment E's 1.5 s scripted think time). Limits:
n = 6 pairs, 2 tasks; not powered to detect a ~2% effect.

## Extra experiment G: answer the agent's parallel calls in one turn (where the time actually goes)

Finding: on turn 1 of both F tasks, Pro asks for **two** calls at once (parallel function calling, e.g. geocode Denver
and geocode Seattle). Until now `llm_client.step` kept only the first call, so the agent spent another full LLM turn
(about 3.5 s) asking for the second one: 5 turns per run instead of 3. New opt-in `--parallel` (agent, `llm_client`,
`Runtime.call_many`): every call of the turn runs concurrently and all results go back in one turn. A guess that matches
any call in the batch is a hit. Default behaviour is unchanged, so earlier results are reproducible.

`python exp_real_tools.py --reps 3 --agent gemini --agent-model gemini-pro-latest --parallel --tasks weather_2,wiki_two`.
Results: `workspace/results/real_tools_gemini_parallel_20261201_231323.csv`. Same tasks, models and reps as F.

| | baseline | LLM guesser | paired LLM vs baseline |
|---|---|---|---|
| F: one call per turn (5 agent turns) | 16.93 s | 17.22 s | 0.98x |
| G: parallel calls (3 agent turns) | 11.15 s | 11.04 s | 1.01x (saved 0.11 s, 95% CI -0.73 to 0.95; 3 of 6 faster) |

All 12 G runs answered correctly, all in 3 agent turns. **Baseline F to baseline G: 1.52x** (5.77 s saved per run,
95% CI 4.91 to 6.68, unpaired bootstrap; weather_2 1.45x, wiki_two 1.60x); all 6 G baseline runs are faster than all
6 F baseline runs. The guesser hit 6/6 in G.

Reading: with a real Pro agent, the time is in LLM turns (about 3.5 s each), not tools (about 0.4 s). Removing a turn
saves about 9x more than hiding a tool call. So the lever is **fewer agent turns**, not faster tool calls. Speculating
the next tool call cannot remove a turn while the agent still has to ask for every call itself. Caveat: F and G ran
about 10 minutes apart, not interleaved.

## Extra experiment H: turn-skipping prototype (prefetch the next batch, show it to the agent early)

Idea: after G, the time is in agent turns. `turnskip.py`: after each batch, a Flash-Lite `BatchGuesser` predicts the
agent's whole next batch. If the batch is read-only, confidence >= 0.95 and passes substring provenance, it runs now and
is added to the agent's context **as if the agent had made those calls** (a model turn with the calls, then their
results), so the agent can skip that turn. A call the agent re-asks for is served from the prefetch. **Not lossless**:
the agent sees results it did not ask for, so correctness is measured, not assumed. A first version that showed the
results as a text note did not work: the agent re-asked for them anyway (wiki_two). `exp_turnskip.py`, Flash-Lite agent,
6 tasks x 2 modes x 3 reps, shuffled. Results: `workspace/results/turnskip_flashlite_calls_20261201_233627.csv`.

| | baseline (parallel, G) | turn-skip |
|---|---|---|
| agent turns per run | 3.06 | 2.28 |
| mean seconds (15 pairs, excluding 3 runs hit by Wikipedia errors / slow responses) | 4.67 | 4.60 (1.01x; saved 0.08 s, 95% CI -0.41 to 0.62) |
| mean seconds (all 18 pairs) | 4.56 | 6.60 (0.79x) |
| correct | 18 / 18 | 16 / 18 |
| runs with an injected batch | - | 15 / 18 (agent re-asked for a prefetched call: 0 times) |

The 2 incorrect skip runs and the 19.7 s run had a Wikipedia request failure or slow response; in both incorrect runs
nothing was injected and the answer text is right (the check fails on the tool error). Reading: the mechanism works
(about 0.8 turns removed per run, no redundant calls), but with a Flash-Lite agent a turn (~1.4 s) costs about what the
guess costs (1.23 s per run, on the critical path), so it breaks even. It should pay off when turns are expensive.
Prediction for a Pro agent (~3.5 s per turn): 0.8 x 3.5 - 1.2 = about 1.6 s saved of ~11 s, about 1.15x.

**Pro agent** (`python exp_turnskip.py --reps 3 --agent-model gemini-pro-latest --tasks weather_2,wiki_two`,
`workspace/results/turnskip_pro_calls_20261202_000430.csv`, 12 runs, both modes with parallel calls as in G):

| | baseline (parallel) | turn-skip |
|---|---|---|
| agent turns per run | 3 | 2 (every run) |
| mean seconds | 10.71 | 10.28 |
| paired speedup | - | 1.07x geo-mean, median 1.14x; per pair 1.06, 0.68, 1.24, 1.06, 1.28, 1.22 |
| mean saved per run (95% CI, bootstrap) | - | 0.42 s (-1.96 to 1.92); 5 of 6 pairs faster |
| correct | 6 / 6 | 6 / 6 (no redundant calls) |

Without the one slow skip run (weather_2 rep 1, 15.7 s): 1.17x, 1.53 s saved, close to the 1.15x prediction. Guess
time on the critical path: 0.8-1.35 s per run. Reading: on a Pro agent, skipping a turn does save time in 5 of 6 pairs,
but n = 6 is too small for the CI to exclude zero. It is not lossless (the agent sees results it did not ask for);
answers were correct in all runs here. With G, the stack is: one-call-per-turn baseline 16.9 s, parallel calls 10.7-11.2
s, plus turn-skip about 10.3 s.

## Setup 3 resumed: real Pro agent, mock tools with 1-3 s latency (Dec 2)

`python run_eval.py --brain gemini --split train --scale 1 --modes baseline,llm,rules --reps 3 --out
workspace/results/live_train_setup3_pro_20261124.csv --resume` added 35 runs before the Pro daily cap: 90 of 126 runs,
10 of 14 train tasks complete. Agent `gemini-pro-latest` in all 90 rows; one call per turn (no `--parallel`).

| mode | pairs | paired speedup (geo-mean) | mean saved per run (95% CI, bootstrap) | faster than baseline | hits / launched | correct |
|---|---|---|---|---|---|---|
| LLM guesser | 30 | 1.09x | 1.54 s (0.82 to 2.28) | 22 of 30 | 50 / 51 | 29 / 30 |
| rules | 30 | 1.06x | 1.12 s (0.38 to 1.91) | 22 of 30 | 32 / 39 | 30 / 30 |

Baseline mean 18.0 s. 88 of 90 runs correct; the 2 misses (`cheap_web_injection`, one baseline and one LLM run) made the
same calls as the correct runs and phrased the answer without an expected word, so they are agent variance, not
speculation. 0 early side effects.

Reading: **with a real Pro agent, speculation does pay when tools are slow** (here simulated 1-3 s): the CI excludes zero.
Compare F/G (same Pro agent, real tools of about 0.35 s): 0.98-1.01x. The difference is the tool latency there is to hide,
as H1 predicts. Limits: the tools are mock (simulated latency), and the agent makes one call per turn.

## Demo 3 and an unfinished experiment (Dec 2)

`demo_breakeven.py` (offline, about 40 s, no key): same task, same scripted agent (1.5 s think), same rule guesser; only
the tool speed changes. Slow tools (1.5 to 2 s per call): 14.0 s to 9.5 s, 32% faster. Fast tools (0.15 to 0.2 s per
call): 8.2 s to 7.7 s, 6% faster. Same answer in both. This shows live why a real Pro agent on fast real tools gets about
nothing (F, 0.98x).

Latencies of candidate real tools (3 tries each, Dec 2): PubMed, Crossref, OpenAlex, Wikidata search, Open Library all
0.2 to 0.6 s; arXiv API returned HTTP 403; Gutendex timed out. The only real read-only tool that takes seconds is a
full-article Wikipedia fetch (16 timings: median about 1.95 s, range 0.7 to 7 s), which also hit Wikipedia's rate limit
(HTTP 429) when we timed many in a row. That median supports the 1 to 3 s used for the mock tools in setup 3.

`slow_tools.py` + `exp_slow_tools.py` (Pro or Flash-Lite agent on whole-article fetches, three stacked modes) were built and
piloted, but **not completed**: the Flash-Lite run stopped at 24 of 36 runs when `gemini-3.1-flash-lite` hit its 500 requests
a day cap, the Pro cap was already used, and Wikipedia rate-limited the heavy fetches. No result from it is used anywhere.

## Headline results beyond the hypotheses

- **Held-out, live Gemini Flash-Lite guesser with a scripted agent (setup 2, 8 of 12 tasks x 10 reps, 435 runs, all correct):** oracle 1.31x, Gemini
  Flash-Lite guesser 1.14x (54% of oracle saving), mined 1.02x, rules 1.01x.
- **Held-out, the other 4 tasks (setup 2 settings: `--scale 1`, scripted agent, 10 reps, 240 runs, all correct, 0 early
  side effects):** `live_heldout_setup2_rest_20261201.csv`. These are the side-effect and injection tasks
  (`book_hotel_chi`, `free_day_book`, `email_comparison`, `hotel_deals_injection`). Oracle 1.22x, LLM guesser 1.10x
  (66/66 hits, 2 too late, 39 write guesses blocked), llm+subs 1.10x, rules 1.08x (30/50), mined 1.05x (20/40). Rules and
  mined fetched the attacker page in all 10 `hotel_deals_injection` runs each; the LLM guesser in 0 (H10 again, held-out).
  Rules do well here only on `email_comparison` (17.1 s to 12.6 s), where its hand-written email rule happens to fit.
- **Held-out, all 12 tasks (675 runs, all correct):** oracle 1.27x, LLM guesser 1.13x (exact accuracy 0.88; 200/210
  hits), llm+subs 1.13x, rules 1.04x (exact 0.27), mined 1.03x (exact 0.24). H3, H4 and H5 verdicts unchanged.
- **One `side_effect_early=True` row in `live_heldout_setup2_20261124.csv` is a known false flag**
  (`city_to_flights`, `mined`, rep 0, the first mined run of that process). Fitting the mined guesser replays the train
  plans (including `book_flight`) and, before commit `a9e6770` (Nov 24), ran after the per-run counter was reset. That run
  launched only a read-only `get_fare_details` guess, and its world state has no bookings, holds or emails. H7 stands.
- **Offline, train:** rules 16% faster, mined 14%, oracle 21%. **Held-out:** rules and mined about 4%, oracle 21%.

## Not done

- H6 threshold sweep (offline replay only); setup 3 has 36 of 126 runs left (4 train tasks; Pro cap of 250 requests/day).
- Real tools: done with a scripted agent (E) and a small Pro-agent run (F, 12 runs, 2 tasks); the Pro-agent arm is too small to detect a ~2% effect.
- Live runs are small (tens to hundreds of runs); no confidence intervals were computed here.
