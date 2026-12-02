# Regroup: where we are and what is left (started Dec 1, 10:55 PM CST)

Shared coordination page. Pull, read the **Do now** list, tick things off, and add a line to the **Log** at the bottom
whenever you push. Keep edits to this file small so we do not conflict.

## One-sentence claim

We guess an agent's next read-only tool call and start it early while the agent is still thinking. On a hit the agent
skips the wait; on a miss we discard the result. The agent's answers do not change.

## What is done

**Khizar (Nov 23 to Dec 1):** Gemini agent and guesser; 26 tasks with a train / held-out split; the 10,920-run sweep,
latency model fit and break-even heatmaps; stale-cache hazard and fix (H8); adversary, canary and lossless checks
(H7, H9, H10); the mined speculator (H3, H4); live runs on train (setup 3, 55 of 126 runs) and held-out (setup 2,
8 of 12 tasks, 435 runs).

**Momin + Claude (Dec 1 evening), all on `main`:**

| What | Where | Result |
|---|---|---|
| Injection safety demo | `demo_injection.py` | naive speculator fetches the attacker page; provenance rule refuses it |
| Hypothesis verdicts H1-H10 | `workspace/VERDICTS.md` | recounted from the raw CSVs |
| A: is substring provenance enough? | `exp_provenance.py` | No: attacker fetched 10/10 with substring-only; 0/10 with URL allowlist; no hits lost |
| B: can the live LLM guesser be fooled? | `exp_llm_injection.py` | 0/60 with a "trusted site" hint in the task; fooled 5/10 without it (hotel task 5/5) |
| C: is guesser confidence trustworthy (H6)? | `exp_calibration.py`, `workspace/figures/h6_threshold.png` | LLM yes (threshold 0.95: wasted launches 11 to 1, precision 0.94 to 0.99); rules and mined no |
| D: token cost | in `VERDICTS.md` | about 2.1-2.6k guesser tokens per run, about 1.6-1.8k per second saved |
| E: real tools (Open-Meteo, Wikipedia) | `real_tools.py`, `exp_real_tools.py` | 90 runs, all correct; LLM guesser 1.08x, oracle 1.10x (scripted agent, 1.5 s think time) |

## Verdicts (details and evidence in `workspace/VERDICTS.md`)

Supported: H1, H2, H3, H6 (LLM guesser only), H7, H8, H9, H10. Refuted: H4 (mined ties rules held-out), H5 as stated
(the LLM guesser keeps its accuracy on unseen tasks).

## Corrections you should know about

- The held-out live run (setup 2) used a **scripted agent**, not a real Gemini agent. Its 1.14x is a real guesser
  against a scripted agent. The only real-Pro-agent data is setup 3 (n=18, about 7%, no CI).
- `exp_real_tools.py --agent gemini` used to run the Pro agent because `.env` sets `GEMINI_MODEL=gemini-pro-latest`.
  Fixed in `166d079`: the agent model is now explicit (`--agent-model`), default Flash-Lite.

## Do now (Khizar)

- [x] `git pull`, then `pip install -r requirements.txt`.
- [x] **Run the real Gemini agent arm on real tools** (the one missing experiment: does the gain hold with a real
      agent's think time?):
      `python exp_real_tools.py --reps 3 --agent gemini --agent-model gemini-pro-latest`
      Start small with `--tasks weather_2,wiki_two` to stay under the Pro 250/day cap. Drop `--agent-model` for a
      cheaper Flash-Lite agent. It prints the agent and guesser model at the start; check them.
- [x] Recount the CSV yourself (paired speedup vs baseline, correctness, hits/launched, too_late) and add a short
      section to `workspace/VERDICTS.md`. Count booleans as the text "True"/"False" (we mis-summed once).
- [x] If quota allows: the 4 missing held-out tasks (done) and the rest of live setup 3 (90 of 126 done; 36 left for after the Pro reset).
- [x] Read `workspace/VERDICTS.md` and say here if any verdict looks wrong. (No verdict wrong; fixed H9 and H5 wording.)

## Do now (Momin + Claude)

- [ ] Learn every number in `VERDICTS.md` (the plan says both of us explain every number unaided).
- [ ] Run `python demo.py` and `python demo_injection.py` once end to end.
- [ ] Build the slides last: problem, idea, safety design, setup, speed results, generalization (rules vs LLM),
      safety results (A and B), limits.

## Honest limits (say them in the talk)

- The main evaluations use mock tools with simulated latency; only experiment E uses real tools, with a scripted agent.
- Live samples are small (tens to hundreds of runs); threshold analysis (C) is an offline replay, not a re-run.
- The README still has no results section; the allowlist only helps if an attacker cannot host on an allowlisted site.

## Log (newest last; one line per push: who, what, commit)

- Dec 1 22:5x Momin+Claude: added this file, experiments A-E, VERDICTS.md (up to `166d079`).
- Dec 1 23:1x Khizar+Claude: experiment F, Pro agent on real tools (weather_2, wiki_two, 3 reps, 12 runs): all correct, 0.98x (no measurable gain; tools are about 2% of a Pro run), section added to `VERDICTS.md`.
- Dec 1 23:5x Momin+Claude: added the slide deck in `presentation/` (19 slides, speaker notes; slide 16-18 updated for experiments F and G). Rebuild: `.venv/bin/python presentation/make_charts.py`, then `node presentation/build_deck.js` (needs pptxgenjs).
- Dec 1 23:5x Khizar+Claude: G (#9) parallel calls in one turn, Pro baseline 16.9 s -> 11.2 s (1.52x). H (#10) turn-skipping prototype (`turnskip.py`): prefetch the agent's predicted next batch and inject it as its own calls; Flash-Lite agent turns 3.06 -> 2.28 but 1.01x (a Flash-Lite turn costs about what the guess costs); predicted ~1.15x with Pro, not measured. Not lossless. #10 also fixes a `--parallel` crash on one-call turns and the H9/H5 wording in `VERDICTS.md`. Held-out 4 missing tasks re-running at `--scale 1` (first try used the 0.1 default; discarded).
- Dec 2 00:1x Khizar+Claude: held-out 4 missing tasks (240 runs, all correct): LLM 1.10x, all 12 held-out tasks LLM 1.13x, oracle 1.27x; the one early-side-effect flag in setup 2 is the pre-`a9e6770` mined-fit artifact (H7 stands). In `VERDICTS.md`.
- Dec 2 00:1x Khizar+Claude: H on a Pro agent (12 runs, all correct): turn-skip 2 turns vs 3, 1.07x (median 1.14x, 5 of 6 pairs faster, CI includes zero; 1.17x without one outlier). In `VERDICTS.md` section H.
- Dec 2 00:4x Khizar+Claude: setup 3 resumed to 90/126 (Pro agent, mock 1-3 s tools): LLM 1.09x, 1.54 s saved (CI 0.82-2.28), rules 1.06x. With real 0.35 s tools the same Pro agent got 0.98-1.01x (F/G): the gain needs slow tools. In `VERDICTS.md`.
- Dec 2 01:xx Momin+Claude: deck rebuilt on the Slidesgo template (`presentation/build_deck_template.py`, 21 slides; the .pptx itself stays out of the public repo because of the template licence, ask Momin for the file or build it with your own copy of the template), 12-task held-out numbers, Pro setup 3 (1.09x) and F/G/H on the real-agent slide, `demo_breakeven.py` (32% vs 6%), `presentation/QA.md`, refreshed calibration numbers. Experiment I (slow real tools) not completed: Flash-Lite 500/day cap, Pro cap used, Wikipedia 429s.
- Dec 2 01:xx Momin+Claude: `presentation/Speculative-Agents-slides.pdf` (the 21-slide deck as a PDF, for viewing; the editable .pptx is on Momin's machine because of the Slidesgo template licence) and `presentation/SPEAKER_GUIDE.md` (every slide: what to say, why, cautions, suggested split, short-time cuts).
- Dec 2 01:xx Momin+Claude: 10-minute plan (`presentation/TEN_MINUTE_PLAN.md`): slides 1-4, 6, 8, 9, 14-17, 19 (about 8:30), Momin takes 1-9, Khizar 14-17, both 19. Hidden-slide .pptx (`Speculative-Agents-10min.pptx`) is on Momin's machine.
- Dec 2 01:xx Momin+Claude: `presentation/SCRIPT_10MIN.md`, a read-aloud script for the 10-minute version (Momin slides 1-9, Khizar 14-17, both 19), with key-point bullets, the demo commands, and the numbers to remember.
- Dec 2 02:xx Momin+Claude: slides and script rewritten together in plain language (slide 2 and 4 simplified, formula replaced by a rule of thumb, jargon removed); `SCRIPT_10MIN.md` is the source of truth; demo output wording now matches the slides; PDF refreshed.
- Dec 2 03:xx Momin+Claude: story version of the talk, 12 slides in the order we built it (simple agent, guess early, safety, smarter guesser, real agent, fewer turns), one main number per slide, only Demo 1 live. `presentation/SCRIPT_STORY.md` and `presentation/Speculative-Agents-story.pdf`; the .pptx (`Speculative-Agents-Story.pptx`) is on Momin's machine. The 21-slide deck is the backup for questions.
- Dec 2 10:3x Momin+Claude: added an architecture slide ("Under the hood", slide 6) and its script; story deck is now 13 slides, about 9:00. Removed a PowerPoint lock file (`~$...pptx`) that was committed by mistake.
