# Likely questions and short answers

Keep each answer to about 20 seconds. Numbers are from `workspace/VERDICTS.md`.

**1. Does it actually speed up an agent on real tools?**
Not on fast real tools. A real Gemini Pro agent on real Open-Meteo and Wikipedia calls gave 0.98x (12 runs, no measurable
gain). We predicted that: a Pro turn takes about 3.5 s and the tool calls we can hide take about 0.4 s, so tools are about 2%
of the run. The same Pro agent on slower tools (1 to 3 s, simulated, matched to real full-page fetches that take about 2 s)
gave 1.09x over 30 pairs, saving about 1.5 s a run, with an interval that excludes zero. The gain tracks how much tool time
there is to hide. Demo 3 shows the same effect live.

**2. So is the idea useless?**
No, it is conditional. It helps when tools are slow relative to the agent's thinking, which is what earlier papers
(PASTE, up to 43.5% on slow tools) tested. We mapped where it stops paying: short think time, fast tools, or a
rate-limited backend (down to 0.86x).

**3. Why mock tools? Isn't that fake?**
We used mock tools to control latency and repeat runs, and we checked their realism: 16 real full-page Wikipedia fetches had
a median of about 2 s (range 0.7 to 7 s), inside the 1 to 3 s we simulated. We also ran real tools (90 runs with a scripted
agent: 1.08x; 12 runs with a real Pro agent: 0.98x). Real public APIs are mostly fast (0.2 to 0.6 s), which is why real
fast tools show little gain.

**4. Is 12 runs enough for the 0.98x?**
No. It is a small run (2 tasks) and cannot detect a 2% effect. We report it as "no measurable gain", and we say why the model
predicts it. The 1.09x result has 30 pairs and its interval excludes zero.

**5. Did it change the agent's answers?**
Plain speculation: no. Transcripts matched the baseline in every one of 624 adversary runs and all answers were correct. The
world differed only by logged traces (temporary reversible holds, or an extra page opened by a wrong guess). Turn-skipping
(a separate experiment) is not lossless, because the agent sees results it did not ask for, so we measured correctness
instead (all correct on Pro, 12 runs).

**6. What about safety? Could it do something harmful early?**
Only read-only tools run early. An adversarial guesser proposing a booking, email or hotel at 100% confidence on every step
caused 0 early writes in 624 runs. The more interesting finding: "only guess values already in context" does not stop a
poisoned search result (the attacker's URL is in the results, 10 of 10 fetched); a URL allowlist did (0 of 10, no hits lost).
The allowlist only helps if an attacker cannot host on an allowed site.

**7. Why does an LLM guesser beat rules and mined patterns?**
Rules and mined patterns fit the tasks they were built on and do not transfer: precision 0.57 and 0.68 on training tasks fell
to 0.17 and 0.15 on held-out tasks; live exact accuracy on all 12 held-out tasks was Gemini 88%, rules 27%, mined 24%. We
expected mined to beat rules and it did not (hypothesis H4, refuted).

**8. Is the confidence from the guesser trustworthy?**
For Gemini, yes: right 99% of the time at 0.95 or higher, 70% at 0.85 to 0.95. A 0.95 threshold cut wasted launches from 11 to
1 for about 12% less saving. For rules and mined patterns, no (their confidences are hand-set). This is an offline replay of
live logs.

**9. What would you do next?**
With a real Pro agent on fast tools, hiding tool time gives about 2%, but removing a model turn gave much more: answering the
agent's parallel calls in one turn made the baseline 1.52x faster, and turn-skipping gave 1.07x on Pro (small run). The next
step is combining speculation with fewer turns on slower tools, with more runs.

**10. How do the numbers relate to the papers' 20 to 43%?**
Their gains come from slow tools. Ours were 1.13x on unseen tasks with simulated 1 to 3 s tools and 1.09x with a real Pro
agent; on fast real tools the gain is near zero. Same mechanism, different tool time.

## If you only remember one thing
"Speculation helps when there is tool time to hide. We measured exactly where that stops, predicted it, and showed that the
safe version needs a URL allowlist, not just a context check."
