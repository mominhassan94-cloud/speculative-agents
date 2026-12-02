# 10-minute run of show

> **Newer version: `SCRIPT_STORY.md`** (12 slides, the build journey). This plan is the older 13-slide option.

> **The read-aloud script is `SCRIPT_10MIN.md`. It is the source of truth.** The cues below are shortened, and the slides were
> reworded in plain language to match that script.

Use `Speculative-Agents-10min.pptx` (hidden slides are skipped in slideshow mode but still there for questions; in
PowerPoint press the slide number then Enter to jump to a hidden one). Target talk time: **8:30**, leaving 1:30 of buffer.

## Slides, timing, who
| # | Slide | Time | Say (one line) | Who |
|---|---|---|---|---|
| 1 | Title | 0:20 | "We guess an agent's next tool call and start it early." | Momin |
| 2 | Agents wait on tools | 0:40 | "46% of this run is the agent waiting; the next step is often predictable." | Momin |
| 3 | The idea | 0:45 | "A small model guesses, we run it early if it's read-only and confident, keep it only on an exact match." | Momin |
| 4 | Where the time goes | 0:45 | "14 s to 9.5 s. Rule of thumb: we save the time a tool takes, as long as the agent is still thinking while it runs." | Momin |
| 6 | Safety rules | 0:25 | "Read-only only, exact match or discard, weak guesses never start. We tried to break all three." | Momin |
| 8 | Speed | 0:45 | "Perfect guessing 1.27x, Gemini 1.13x on tasks it never saw, rules 1.04x. Agent scripted, guesser real." | Momin |
| 9 | Generalization | 0:35 | "Rules and mined patterns learned the tasks: 88% exact for Gemini, about 25% for the others." | Momin |
| 14 | The obvious defense fails | 0:50 | "'Only use what it has seen' let the fake attacker site through 10 of 10; an approved-website list stopped it." | Khizar |
| 15 | Demo 2 | 0:40 | Run `python demo_injection.py` (about 5 s), point at YES then REFUSED. | Khizar |
| 16 | Demo 3 | 1:10 | Start `python demo_breakeven.py` as you arrive (about 40 s) and talk while it runs: slow tools 32%, fast tools 6%. | Khizar |
| 17 | Real agents and real tools | 1:05 | "Same Pro agent: 0.98x on fast real tools, 1.09x on 1 to 3 s tools. The gain tracks tool time." | Khizar |
| 19 | What to remember | 0:30 | Three takeaways, then "questions". | both |
| 20 | Thank you | | Leave it up. | both |

Total about 8:30. Hidden: 5 (Demo 1), 7, 10, 11, 12, 13, 18, 21.

## What the cuts cost, and how to cover it in one sentence
- **Demo 1 / slide 5:** slide 4 has the same 14.0 s vs 9.5 s. Skip it live.
- **Setup (7):** say "26 tasks, 12 held out that no guesser saw" inside slide 8.
- **Heatmap, model fit, confidence (10, 11, 12):** keep for questions. One line in slide 16: "we mapped when it pays."
- **Safety numbers (13):** say "0 early writes in 624 attacked runs" in slide 6 or 14.
- **Limits (18):** say it in slide 17 and 19: "small samples and mostly simulated tools, and we say so."

## Do before you start (2 minutes)
1. Two terminal windows already open in the repo with the venv ready, commands typed but not run:
   `python demo_injection.py` and `python demo_breakeven.py`.
2. Presentation mode on, notes closed, screen mirrored. Do not run anything that calls Gemini or Wikipedia (daily caps).
3. A screen recording of each demo ready in case a run fails.

## If they ask "does it help on real tools?" (say this)
"Not on fast real tools. A real Pro agent on real Open-Meteo and Wikipedia calls gave 0.98x, because tool calls are about 2% of
a Pro turn. On slower tools it gave 1.09x with an interval that excludes zero. The gain tracks how much tool time there is
to hide. Demo 3 shows that."

## If you run long
Skip slide 9 first, then slide 6. If you run very long: slides 1, 2, 3, 4, 16, 17, 14, 19.
