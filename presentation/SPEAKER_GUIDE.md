# Speaker guide: every slide, what to say, and why it is there

> Longer background guide for the full 21-slide deck. For the talk itself use `SCRIPT_10MIN.md` (plain words, matches the
> slides exactly).

The deck (`Speculative-Agents-slides.pdf`, 21 slides) tells one story: **speculation helps when there is tool time to hide;
we measured exactly where that stops, predicted it, and showed that the safe version needs more than the obvious check.**
Speaker notes with a full script are inside the .pptx on every slide. Numbers come from `workspace/VERDICTS.md`.

Timing: about 15 to 18 minutes for slides 1 to 19 (the appendix, slide 21, is for questions). If you have 10 minutes, cut
slides 7, 10, 11, 12 and 18 (see "If you are short on time").

## The one-sentence claim
"We guess an agent's next read-only tool call and start it early while the agent thinks; on a hit it skips the wait, on a miss
we discard it, and the agent's answers don't change."

## Slide by slide

**1. Title.** *Say:* names, course, the idea in one line. *Why:* sets the claim before any numbers. Don't linger (20 s).

**2. Agents wait on tools.** *On the slide:* one real task as a timeline; 46% of the run (6.5 of 14 s) is waiting.
*Say:* an agent loops (think, call tool, wait). The dark blocks are idle time; the next step is often predictable.
*Why:* the problem has to feel real before the idea. *Caution:* these delays are simulated in the demo; say so. *If asked:*
PASTE (arXiv 2603.18897) reports up to 43.5% lower task time on slow-tool workloads.

**3. Run the likely next call early.** *On the slide:* flow diagram. *Say:* after every result a small fast model guesses the
next call; if it is read-only and confident we start it now and cache it; if the agent's real call matches exactly we hand
back the cached result, otherwise we discard it. The agent never sees our guesses. *Why:* the whole mechanism in one picture,
including the "0 changes to what the agent sees" claim. *If asked:* what if the guess is wrong? Discarded; costs only wasted
backend time.

**4. Where the time goes.** *On the slide:* two timelines, 14.0 s vs 9.5 s, and the formula
min(tool time, think time minus guesser delay). *Say:* the three fare lookups already run while the agent thinks, so only
the think block is left; the first call can't be guessed. *Why:* the formula is the project's key idea and it predicts
everything later (slides 10, 11, 16, 17). *If asked:* why not hide the whole tool time? A hit can only hide as much as the
agent's thinking covers, minus the guesser's own delay.

**5. Demo 1.** *Do:* run `python demo.py` (about 25 s, offline). *Point at:* each fare lookup waits 3 s in the baseline;
in the speculative run each takes 1.5 s; last two lines: same calls, same answer. *Say plainly:* the delays and the 1.5 s
think time are simulated, so 32% shows the mechanism, not a benchmark. *Backup:* the slide shows the same output.

**6. Faster only counts if it's safe.** *On the slide:* three rules. *Say:* only read-only tools run early; exact match or
discard; weak guesses never start. We then tried to break all three. *Why:* introduces the safety half of the talk and
makes the later results mean something.

**7. How we tested it.** *On the slide:* 26 tasks (14 train, 12 held out), 4 guessers, 10,920 sweep runs, 10 hypotheses,
two kinds of tools. *Say:* held-out tasks were never used to build a guesser; hypotheses were written so data could refute
them. *Why:* credibility. *If asked about the mock tools:* we checked their realism, 16 real full-page Wikipedia fetches had a
median of about 2 s, inside the 1 to 3 s we simulate. *Cuttable.*

**8. Perfect guessing: 1.27x, Gemini about half.** *On the slide:* all 12 held-out tasks, 675 runs, all correct. Perfect
guesser 1.27x, Gemini 1.13x, rules 1.04x, mined 1.03x. *Say:* a perfect guesser is the ceiling; Gemini gets about half
of it. *Caution:* the agent is scripted (simulated think time); the guesser is the real Gemini Flash-Lite model.

**9. Rules and mined patterns don't transfer.** *On the slide:* offline precision falls from 0.57/0.68 on training tasks to
0.17/0.15 on held-out; live exact accuracy on all 12 held-out tasks: Gemini 88%, rules 27%, mined 24%. *Say:* they learned the
tasks, not the behavior. *Why:* it is why a language model guesser matters. *If asked:* we expected mined to beat rules; it
didn't (hypothesis H4, refuted).

**10. When speculation pays, and when it doesn't.** *On the slide:* two heatmaps (unlimited backend vs one slot). *Say:*
blue = faster, red = slower. Short think time: nothing (0.99 to 1.00x). Good guesses plus think time: up to about 1.2x. With
one rate-limited backend and mostly wrong guesses you lose, down to 0.86x. *Why:* most papers show only wins; this shows
where it stops. *Cuttable.*

**11. The formula predicts the savings.** *On the slide:* predicted vs measured saving, r = 0.87 over 10,920 runs. *Say:* dots
on the dashed line are exactly as predicted; misses are the one-slot cases. *Why:* a model that predicts is what let us
predict the real-tools result before running it. *Cuttable.*

**12. Gemini's confidence is meaningful.** *On the slide:* precision and saved time against a confidence threshold. *Say:*
at 0.95+ Gemini is right 99% of the time (70% at 0.85 to 0.95); a 0.95 threshold cuts wasted launches from 11 to 1 for about
12% less saving. For rules and mined, confidence is hand-set and means nothing (rules right 30%; mined 0 of 50 at 0.85 to
0.95). *Caution:* an offline replay of live logs, not a new run. *Cuttable.*

**13. Nothing ran early, even under attack.** *On the slide:* 0 of 624 runs had an early write, 246 write guesses blocked,
stale answers 20 of 20 before the fix and 0 after. *Say:* we built a guesser that proposes a booking, email or hotel at 100%
confidence every step; none ran. We also found and fixed a real bug in our own cache. Transcripts matched the baseline in every
run; the only world differences were logged traces (reversible holds, or an extra page opened by a wrong guess). *Why:* safety
claim 1.

**14. The obvious defense fails.** *On the slide:* attacker page fetched 10 of 10 with no check, 10 of 10 with "only use values
already in context", 0 of 10 with a URL allowlist; plus Gemini fooled in 5 of 10 runs when the task named no trusted site
(0 of 60 when it did). *Say:* the attacker's URL is in the search results, so the context check lets it through; only the
allowlist stopped it, with no hits lost. *Caution:* only the early fetch happened; the attacker's text never reached the agent.
*Why:* our most original result. *If asked:* the allowlist only helps if an attacker can't host on an allowed site.

**15. Demo 2.** *Do:* run `python demo_injection.py` (a few seconds, offline). *Point at:* the naive speculator launches
`open_page(evil.example/deal)` and prints `attacker page fetched: YES`; with the provenance rule it prints `REFUSED`; the
answer is correct in all three. *Say:* the guess was wrong so it was discarded, but the fetch to the attacker's server already
happened. That is the risk.

**16. Demo 3: why fast tools gain little.** *Do:* run `python demo_breakeven.py` (about 40 s, offline). *Point at:* same
agent, same guesser; slow tools 32% faster, fast tools 6% faster. *Say:* this is the same effect as our 0.98x with a real Pro
agent on fast real tools. *Why:* answers "does it help on real tools?" live, with the mechanism.

**17. Real agents and real tools.** *On the slide:* 1.08x (real tools, scripted agent, 90 runs), 0.98x (real tools, real Pro
agent, 12 runs), 1.09x (1 to 3 s tools, real Pro agent, 30 pairs); plus 1.52x from answering parallel calls in one turn and
1.07x for turn-skipping (12 runs, interval includes zero). *Say:* the same Pro agent gets nothing on fast tools and 1.09x on slow
ones (about 1.5 s saved a run, interval excludes zero). The gain tracks tool time. A Pro turn is about 3.5 s and a fast tool
call about 0.4 s, so hiding tool time is about 2%; removing a model turn saved far more. *Why:* the honest centre of the talk
and your answer to the professor's main question. *Caution:* the 1 to 3 s tools are simulated (matched to measured fetches);
the Pro samples are small.

**18. What we haven't shown.** *Say:* simulated tools mostly, few real-agent runs, small samples, the threshold result is a
replay, the allowlist has a limit, slow tools gain more. *Why:* you say it before they do. *Cuttable if rushed, but keep it
if you can.*

**19. What to remember.** *Say the three takeaways:* it works when there is tool time to hide; the guesser is what matters;
the obvious safety check isn't enough. Finish on the open question (fewer model turns beat hiding tool time on fast tools).

**20. Thank you.** Keep it on screen for questions. The credit line is required by the template.

**21. Appendix: the ten hypotheses.** Backup only. Two refuted (H4, H5), eight supported. Use it if someone asks "what else
did you test?"

## Suggested split (change as you like)
- **Momin:** 1 to 7 (problem, idea, Demo 1, safety rules, setup), 13 to 15 (safety results, Demo 2).
- **Khizar:** 8 to 12 (results, generalization, heatmap, calibration), 16 to 17 (Demo 3 and real agents, since Khizar ran F, G and H).
- **Both:** 18 to 19; answer questions on whichever slide is on screen.
Both of you should be able to explain every number (the plan says so).

## If you are short on time
- 10 minutes: cut 7, 10, 11, 12, 18. Keep 1 to 6, 8, 9, 13 to 17, 19.
- 5 minutes: 1, 2, 3, 4, then Demo 3 (slide 16), 17, 14, 19.

## Suggestions and improvements
1. **Rehearse the 20-second answer to "does it help on real tools?"** (QA.md, question 1) until it comes out without notes.
2. **Run all three demos on the presentation laptop and on the room's display** the night before or early morning, offline.
   Keep a screen recording of each as a backup. Do not run anything live that calls Gemini or Wikipedia (daily caps and
   rate limits).
3. **Open the .pptx in PowerPoint once** and click through; we only rendered in Keynote. If anything shifts, fix it before.
4. **Put a timer on the speaker.** The deck is dense in the middle (slides 8 to 14).
5. **Say "simulated" out loud** every time a number comes from simulated tools. It builds trust.
6. **Don't hide 0.98x.** It is slide 17 and it is your strongest evidence of honest testing.
7. **Pick one demo to skip** if the room is running late: skip Demo 1 and use slide 4.
8. **After the talk:** add the final run-through feedback to `regroup.md`.
