# Hypothesis verdicts (H1-H10), recounted from the raw result files

Written Dec 1 from `workspace/results/*.csv` (booleans counted as "True"/"False" text, not numbers) and
`workspace/figures/*.png`. Everything runs on **mock tools with simulated latency**. "Live" means a real Gemini
agent and guesser calling those mock tools.

| ID | Hypothesis (short) | Verdict | Evidence |
|---|---|---|---|
| H1 | Saving per hit follows min(D, T-s); run saving follows p x that | **Supported** | `sweep_20261124.csv`, 10,920 paired runs; measured vs predicted saving r = 0.87; `figures/sweep_model_fit.png` sits on the y = x line. Deviation: with one backend slot and a wrong guess, measured saving is below the model (contention). |
| H2 | Net-negative when tools are fast, think time short, or guesser slow | **Supported (conditional)** | `figures/sweep_breakeven_s0.5.png`: at think time T <= 0.5 units speedup is 0.99-1.00 everywhere (no gain). With one rate-limited backend slot and p <= 0.25, speedup falls to 0.86-0.90 (a real loss). With an unlimited backend a bad guesser costs about 1%. |
| H3 | Hand-written rules do not generalize | **Supported** | Offline precision, rules: train 0.57, held-out 0.17. Live held-out exact guess accuracy: rules 0.10. |
| H4 | Mined guesser beats rules held-out | **Refuted** | Offline held-out: mined precision 0.15 vs rules 0.17; hits 12 vs 12. Live held-out exact accuracy: mined 0.11 vs rules 0.10. Mined only wins on train (0.68 vs 0.57). Caveat: we scored top-1, not the top-3 recall the hypothesis named. |
| H5 | LLM tool-name accuracy is about 3x its exact-call accuracy | **Refuted as stated** | Live train: name 0.97, exact 0.94; live held-out exact 0.93. The gap is small, so the LLM guesser keeps its accuracy on unseen tasks. |
| H6 | Confidence threshold raises precision, lowers waste, small cost in time | **Not tested** | Threshold sweep was never run. |
| H7 | Safety gate allows zero early side effects, even under an adversary | **Supported** | `adversary_20261124.csv`: `side_effect_early` True in 0 of 624 runs. Adversary write guesses blocked: 246 (192 in the +prep modes). Holds left over: 0 in every mode. |
| H8 | Old cache can serve a stale hit after a write | **Supported, then fixed** | `hazard_20261124.csv`: per-run cache served a stale read in 20 of 20 runs; per-step and invalidate-on-write served 0 of 20. |
| H9 | Agent-visible transcript and final world are identical across modes | **Supported with caveats** | Transcript hash equals baseline in 78/78 runs in every mode, and answers were correct in 624/624. World state equals baseline in all runs except: `rules` (9 runs: poisoned page opened) and the `+prep` modes (`holds_placed` / `holds_released` counters, which are temporary reversible holds). Bookings and emails never differed. |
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

## Headline results beyond the hypotheses

- **Live Gemini, held-out (setup 2, 8 of 12 tasks x 10 reps, 435 runs, all correct):** oracle 1.31x, Gemini
  Flash-Lite guesser 1.14x (54% of oracle saving), mined 1.02x, rules 1.01x.
- **Offline, train:** rules 16% faster, mined 14%, oracle 21%. **Held-out:** rules and mined about 4%, oracle 21%.

## Not done

- H6 threshold sweep; 4 of 12 held-out tasks live; most of live setup 3 (Pro cap of 250 requests/day).
- No experiment on real (non-mock) tools.
- Live runs are small (tens to hundreds of runs); no confidence intervals were computed here.
