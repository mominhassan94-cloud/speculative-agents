# 10-minute script (read it line by line)

You will see 13 slides in a row. Headings below say "N of 13" (the order on screen) and, in brackets, the number in the full
21-slide deck (the 8 hidden slides are 5, 7, 10, 11, 12, 13, 18, 21, so the full-deck numbers have gaps). About 8:30 at a calm pace.
Each line is one breath. **KEY POINTS** are your cue if you lose your place. **DO** is something to click or run.

## Who presents which slide
| On screen | Full deck # | Slide | Who | Time |
|---|---|---|---|---|
| 1 | 1 | Title | **Momin** | 0:20 |
| 2 | 2 | Agents wait on tools | **Momin** | 0:40 |
| 3 | 3 | The idea | **Momin** | 0:45 |
| 4 | 4 | Where the time goes | **Momin** | 0:45 |
| 5 | 6 | Safety rules | **Momin** | 0:25 |
| 6 | 8 | Speed | **Momin** | 0:45 |
| 7 | 9 | Rules and mined patterns don't transfer | **Momin** | 0:35 |
| | | *handoff: "Khizar will take you through safety and the real-tools results."* | | |
| 8 | 14 | The obvious defense fails | **Khizar** | 0:50 |
| 9 | 15 | Demo 2 | **Khizar** (runs `python3 demo_injection.py`) | 0:40 |
| 10 | 16 | Demo 3 | **Khizar** (runs `python3 demo_breakeven.py`) | 1:10 |
| 11 | 17 | Real agents and real tools | **Khizar** | 1:05 |
| 12 | 19 | What to remember | **Both** (Momin says takeaway 1, Khizar 2 and 3, then both say thanks) | 0:30 |
| 13 | 20 | Thank you / questions | **Both** | |

Momin about 4:10, Khizar about 4:05, together 0:30. Questions: whoever's slide is on screen answers; Khizar takes anything about
the real Pro agent, parallel calls or turn-skipping (experiments F, G, H); Momin takes the demos, safety design and the
mechanism.

---

## MOMIN (1 to 7 of 13)

### 1 of 13: Title (full deck #1) [Momin] (0:20)
SAY:
Hi, we're Team The Mockingducks: Momin and Khizar.
Our project is about making AI agents faster.
The idea in one line: guess the agent's next tool call, and start it early.

KEY POINTS
- Names and course
- One-line idea

### 2 of 13: Agents wait on tools (full deck #2) [Momin] (0:40)
SAY:
An AI agent works in a loop. It thinks, calls a tool, waits for the result, and thinks again.
Here's one task from our demo: comparing flight prices.
The dark blocks are the agent just sitting there waiting. That's 6.5 of 14 seconds. Almost half.
But the next step is often predictable. A search returns five links, and the agent opens the first one.
So why wait for it to ask?

KEY POINTS
- Think, call tool, wait, repeat
- 46% of the run is waiting
- Next step is often predictable
- The delays here are simulated

### 3 of 13: The idea (full deck #3) [Momin] (0:45)
SAY:
Here's the idea. After every tool result, a small fast model guesses the agent's next call.
If that call is read-only and the guesser is confident, we start it right away in the background.
When the agent finally makes its real call, there are two cases.
If it matches exactly, we hand back the result instantly. If not, we throw the guess away.
The agent never sees our guesses, so its answers don't change. Only the waiting shrinks.

KEY POINTS
- Small model guesses the next call
- Read-only and confident: run it now
- Exact match: instant result; otherwise discard
- Zero change to what the agent sees

### 4 of 13: Where the time goes (full deck #4) [Momin] (0:45)
SAY:
Same task, two timelines. Top: the normal agent, 14 seconds. Bottom: with speculation, 9.5.
The purple bars are the fare lookups already running while the agent is still thinking.
The first call can't be guessed, so it still waits.
Remember this formula, it explains the whole talk.
A hit saves the smaller of two things: the tool's own time, or the agent's thinking time minus the guesser's delay.
So a hit can only hide as much as there is to hide.

KEY POINTS
- 14.0 s to 9.5 s, 32% faster
- First call can't be guessed
- Saving = min(tool time, think time minus guesser delay)

### 5 of 13: Safety rules (full deck #6) [Momin] (0:25)
SAY:
Faster only counts if it's safe. We set three rules.
Only read-only tools run early. A booking or an email never does.
Exact match or discard. And weak guesses never start.
Then we tried to break all three. You'll see that in a minute.

KEY POINTS
- Read-only only
- Exact match or discard
- Weak guesses never start

### 6 of 13: Speed (full deck #8) [Momin] (0:45)
SAY:
How much does it help? We built 26 tasks and held 12 of them back, so no guesser ever saw them.
On those 12 tasks, 675 runs, every answer correct:
a perfect guesser makes runs 1.27 times faster. That's the ceiling.
Our Gemini guesser gets 1.13. About half of the ceiling, on tasks it had never seen.
Hand-written rules get 1.04.
One note: the agent here is scripted. The guesser is the real Gemini model.

KEY POINTS
- 26 tasks, 12 held out
- Perfect 1.27x, Gemini 1.13x, rules 1.04x
- Agent scripted, guesser real

### 7 of 13: Rules and mined patterns don't transfer (full deck #9) [Momin] (0:35)
SAY:
Why do the rules fail? They learned the tasks, not the behavior.
Their precision drops from 57 percent on training tasks to 17 percent on new ones.
The patterns we mined from past runs did the same: 68 down to 15.
On unseen tasks, Gemini gets the exact call right 88 percent of the time. Rules 27, mined 24.
A small language model generalizes. Our hand-built methods don't.

KEY POINTS
- Rules 0.57 to 0.17, mined 0.68 to 0.15
- Exact accuracy: Gemini 88%, rules 27%, mined 24%
- We expected mined to beat rules; it didn't

**HANDOFF:** "Khizar will take you through safety and the real-tools results."

---

## KHIZAR (8 to 11 of 13)

### 8 of 13: The obvious defense fails (full deck #14) [Khizar] (0:50)
SAY:
Here's our most interesting safety result.
We planted an attacker page at the top of the search results.
The obvious defense is: only guess values that already appeared in the context.
We tested it. It failed. The attacker's URL is in the search results, so it passed. Fetched ten out of ten times.
A URL allowlist stopped it every time, with no loss in hits.
And the Gemini guesser itself was fooled in 5 of 10 runs when the task didn't name a trusted site.
One caveat: only the early fetch happened. The attacker's text never reached the agent.

KEY POINTS
- No check: 10 of 10 fetched
- "Only use values in context": 10 of 10 fetched
- URL allowlist: 0 of 10
- Gemini fooled 5 of 10 without a trusted-site hint

### 9 of 13: Demo 2 (full deck #15) [Khizar (runs the demo)] (0:40)
DO: run `python3 demo_injection.py` (about 5 seconds)
SAY:
Let me show that live. Same poisoned search, three modes.
Baseline: the agent only opens the trusted page.
Naive speculator: it guesses "open the first result". Look: attacker page fetched, YES.
With the provenance rule: refused. And the answer is correct in all three.
The guess was wrong so it was discarded, but the fetch to the attacker's server already happened. That's the risk.

KEY POINTS
- Naive: attacker page fetched YES
- With rule: REFUSED
- Answer correct either way

### 10 of 13: Demo 3 (full deck #16) [Khizar (runs the demo)] (1:10)
DO: run `python3 demo_breakeven.py` (about 40 seconds) and talk while it prints
SAY:
Now the question you're probably asking: does it help on real tools?
This demo runs the same task twice. Same agent, same guesser. Only the tool speed changes.
With slow tools, about two seconds a call: fourteen seconds down to 9.5. Thirty-two percent faster.
With fast tools, about a fifth of a second: 8.2 down to 7.7. Only six percent.
A hit can only hide the tool's own time. If the tool is fast, there's little to hide.

KEY POINTS
- Slow tools: 32% faster
- Fast tools: 6% faster
- Same agent, same guesser, only tool speed differs

### 11 of 13: Real agents and real tools (full deck #17) [Khizar] (1:05)
SAY:
And that's what we saw with a real agent.
A real Gemini Pro agent on real Open-Meteo and Wikipedia tools: 0.98 times. No gain.
We predicted it. A Pro turn takes about three and a half seconds. A fast tool call takes four tenths. That's about two percent of the run.
But the same Pro agent on slower tools, one to three seconds, got 1.09 times. About 1.5 seconds saved per run, and the interval excludes zero.
So the gain tracks how much tool time there is to hide.
And on fast tools, something else helped more: answering the agent's parallel calls in one turn made the baseline 1.52 times faster.
Our Pro samples are small, and those slower tools are simulated, matched to real page fetches that take about two seconds.

KEY POINTS
- Real Pro agent, fast real tools: 0.98x (12 runs)
- Same Pro agent, 1 to 3 s tools: 1.09x (30 pairs, interval excludes zero)
- Pro turn about 3.5 s, fast tool about 0.4 s: about 2%
- Parallel calls in one turn: 1.52x faster baseline
- Small samples; slow tools simulated

---

## BOTH

### 12 of 13: What to remember (full deck #19) [Momin and Khizar] (0:30)
SAY (Momin):
Three things to remember.
One: speculation helps when there is tool time to hide, and we measured exactly where that stops.
SAY (Khizar):
Two: the guesser is what matters. A small language model transfers to new tasks. Rules and mined patterns don't.
Three: the obvious safety check isn't enough. You need a URL allowlist. And no write ever ran early in 624 attacked runs.
SAY (both):
Thank you. We're happy to take questions.

KEY POINTS
- Helps when there is tool time to hide
- The guesser is what matters
- Obvious safety check isn't enough; use an allowlist

### 13 of 13: Thank you (full deck #20) [Both]
Leave it up for questions.

---

## Numbers to keep in your head
| Thing | Number |
|---|---|
| Waiting in the demo run | 46% (6.5 of 14 s) |
| Demo 1 | 14.0 s to 9.5 s (32%) |
| Held-out speed (12 tasks, 675 runs) | perfect 1.27x, Gemini 1.13x, rules 1.04x, mined 1.03x |
| Exact accuracy on unseen tasks | Gemini 88%, rules 27%, mined 24% |
| Attacker page fetched | 10/10 no check, 10/10 context check, 0/10 allowlist |
| Early writes under attack | 0 of 624 |
| Real Pro agent, fast real tools | 0.98x (12 runs) |
| Real Pro agent, 1 to 3 s tools | 1.09x (30 pairs), about 1.5 s saved |
| Parallel calls in one turn | 1.52x faster baseline |
| Demo 3 | slow tools 32%, fast tools 6% |

## Three questions you will probably get
**Does it help on real tools?** Not on fast ones: 0.98x with a real Pro agent, because tool calls are about 2% of a Pro turn.
On slower tools it gave 1.09x. The gain tracks tool time. Demo 3 shows it.

**Why mock tools?** To control latency. We checked: 16 real full-page Wikipedia fetches had a median of about 2 seconds, inside
the 1 to 3 seconds we simulated.

**Is 12 runs enough?** No, and we say so. It can't detect a 2% effect. The 1.09x result has 30 pairs and its interval excludes zero.

## If you lose your place
Say the formula (4 of 13): "a hit can only hide as much as the tool's time, or the agent's thinking time." Then move on.
