# 10-minute script (read it line by line)

> **Newer version: `SCRIPT_STORY.md`** (12 slides, follows how we built it, fewer details). This 13-slide script is the older option.

You will see 13 slides in a row. Headings say "N of 13" (the order on screen) and, in brackets, the number in the full 21-slide
deck (the 8 hidden slides are 5, 7, 10, 11, 12, 13, 18, 21). The slides and this script were rewritten together in plain words:
**what is on the slide is what you say.** About 8:30 at a calm pace.
Each line is one breath. **KEY POINTS** are your cue if you lose your place. **DO** is something to click or run.

## Who presents which slide
| On screen | Full deck # | Slide | Who | Time |
|---|---|---|---|---|
| 1 | 1 | Title | **Momin** | 0:20 |
| 2 | 2 | Agents wait on tools | **Momin** | 0:40 |
| 3 | 3 | The idea: guess early | **Momin** | 0:45 |
| 4 | 4 | Where the time goes | **Momin** | 0:45 |
| 5 | 6 | Faster only counts if it's safe | **Momin** | 0:25 |
| 6 | 8 | How much faster? | **Momin** | 0:45 |
| 7 | 9 | Simple methods fail on new tasks | **Momin** | 0:35 |
| | | *handoff: "Khizar will take you through the safety tests and the real-agent results."* | | |
| 8 | 14 | The obvious safety check fails | **Khizar** | 0:50 |
| 9 | 15 | Demo 2: a fake attacker website | **Khizar** (runs `python3 demo_injection.py`) | 0:40 |
| 10 | 16 | Demo 3: why fast tools gain little | **Khizar** (runs `python3 demo_breakeven.py`) | 1:10 |
| 11 | 17 | What about a real AI agent? | **Khizar** | 1:05 |
| 12 | 19 | What to remember | **Both** (Momin says 1, Khizar says 2 and 3, then both say thanks) | 0:30 |
| 13 | 20 | Thank you / questions | **Both** | |

Momin about 4:10, Khizar about 4:05, together 0:30. Questions: whoever's slide is on screen answers; Khizar takes anything about
the real Pro agent or the parallel-calls result; Momin takes the demos, the safety rules and the main idea.

## Words we use (say them the same way every time)
- **guesser** = the small, fast AI that guesses the agent's next tool
- **"safe to run early"** = the tool only reads information (no booking, no emailing) and the guess is confident
- **approved-website list** = the safety check that only allows known, trusted websites (the demo prints this as "provenance rule")
- **"our idea"** = guess the next tool and start it early

---

## MOMIN (1 to 7 of 13)

### 1 of 13: Title (full deck #1) [Momin] (0:20)
SAY:
Hi, we're Team The Mockingducks: Momin and Khizar.
Our project is about making AI agents faster.
The idea in one line: guess the agent's next tool, and start it early.

KEY POINTS
- Names and course
- One-line idea

### 2 of 13: Agents wait on tools (full deck #2) [Momin] (0:40)
SAY:
An AI agent works in steps. It thinks, uses a tool, waits for the answer, and then thinks again.
Here is one real task from our demo: comparing flight prices.
The dark boxes are the agent just waiting for a tool. Add them up, and it's almost half the time: 6.5 seconds out of 14.
Here's the key point. The agent's next step is often easy to guess.
For example, after searching flights, it will almost always look up the price of each flight next.
So what if we start that lookup early, before the agent even asks?

KEY POINTS
- Think, use a tool, wait, repeat
- Almost half the time is waiting (6.5 of 14 s)
- The next tool is often easy to guess
- (The delays in this demo are simulated)

### 3 of 13: The idea: guess early (full deck #3) [Momin] (0:45)
SAY:
Here's our idea. After each step, a small, fast AI guesses which tool the agent will use next.
If that tool is safe to run early, we start it right away in the background and save the answer.
Then the agent asks for its real tool.
If it's the same as our guess, we hand over the saved answer instantly. No waiting.
If it's different, we throw our guess away and run the real one.
The agent never knows we guessed, so its answers don't change. It just waits less.

KEY POINTS
- A small AI guesses the next tool
- Safe to run early: start it now, save the answer
- Same as the guess: instant. Different: throw it away
- Zero change to the agent's answers

### 4 of 13: Where the time goes (full deck #4) [Momin] (0:45)
SAY:
Same task, two timelines.
The top row is the normal agent: 14 seconds.
The bottom row is with our idea: 9.5 seconds.
See the purple bars? Those are the price lookups. They are already running while the agent is still thinking.
So when the agent asks for them, the answers are already there.
The very first step can't be guessed, so that one still waits.
The result: 32 percent faster, and our guesses were right three out of three times.
Remember this rule of thumb: we save the time a tool takes, as long as the agent is still thinking while it runs.

KEY POINTS
- 14 seconds vs 9.5 seconds (32% faster)
- Purple bars = lookups already running while the agent thinks
- First step can't be guessed
- Rule of thumb: we save the time a tool takes

### 5 of 13: Faster only counts if it's safe (full deck #6) [Momin] (0:25)
SAY:
Going faster only matters if it's safe. So we set three rules.
One: only tools that just read information run early. Booking a flight or sending an email never does.
Two: we only use a guess if it matches the real request exactly. Otherwise we throw it away.
Three: if the guesser isn't confident, we don't start anything.
Then we tried to break these rules. That's coming up.

KEY POINTS
- Only safe, read-only tools run early
- Use a guess only if it's exact
- Skip unsure guesses

### 6 of 13: How much faster? (full deck #8) [Momin] (0:45)
SAY:
So how much faster does it make things?
We made 26 tasks and kept 12 of them hidden. No guesser was ever built using those 12.
On those 12 new tasks, a perfect guesser would make runs 1.27 times faster. That's the best possible.
Our Gemini guesser gets 1.13 times. That's about half of the best possible, on tasks it had never seen.
Simple hand-written rules only get 1.04.
One note: in this test the agent is scripted. The guesser is the real Gemini model.

KEY POINTS
- 26 tasks, 12 kept hidden
- Best possible 1.27x, our Gemini guesser 1.13x, hand-written rules 1.04x
- Agent scripted, guesser real

### 7 of 13: Simple methods fail on new tasks (full deck #9) [Momin] (0:35)
SAY:
Why do the simple methods fail? They memorized our tasks instead of learning the behavior.
Look at the chart. On the tasks they were built for, the hand-written rules guess right 57 percent of the time. On new tasks, only 17 percent.
The patterns we learned from past runs did the same: 68 percent down to 15.
The Gemini guesser holds up. On brand-new tasks it picks the exact next tool 88 percent of the time. Rules get 27, learned patterns 24.
So a small language model is what carries over to new tasks.

KEY POINTS
- Rules: 57% down to 17%. Learned patterns: 68% down to 15%
- On brand-new tasks: Gemini 88%, rules 27%, learned patterns 24%

**HANDOFF:** "Khizar will take you through the safety tests and the real-agent results."

---

## KHIZAR (8 to 11 of 13)

### 8 of 13: The obvious safety check fails (full deck #14) [Khizar] (0:50)
SAY:
Now the part we find most interesting: a safety test.
We planted a fake attacker website at the top of the search results.
A natural safety rule is: only guess things the agent has already seen.
That didn't work. The attacker's site was in the search results, so it counted as "seen". Our system fetched it ten times out of ten.
What worked was an approved-website list. Zero out of ten, and we lost no speed.
The Gemini guesser itself was also fooled in 5 of 10 runs when the task didn't say which site to trust.
One note: only the early fetch happened. The agent never read the attacker's text.

KEY POINTS
- No check: attacker fetched 10 of 10
- "Only use what it has seen": still 10 of 10
- Approved-website list: 0 of 10, no speed lost
- Gemini fooled in 5 of 10 when no trusted site was named

### 9 of 13: Demo 2: a fake attacker website (full deck #15) [Khizar] (0:40)
DO: run `python3 demo_injection.py` (about 5 seconds)
SAY:
Let me show that live. Same fake attacker website, three runs.
First run, no guessing: the agent opens only the trusted page.
Second run, a guesser with no safety rule: it guesses the first result, which is the attacker's page. See it say "fetched: YES".
Third run, with the approved-website list: refused.
The final answer is right every time, but in the second run the attacker's site was already contacted. That's the risk.

KEY POINTS
- Naive guesser: fetched YES
- With the safety rule: REFUSED
- Answer right either way

### 10 of 13: Demo 3: why fast tools gain little (full deck #16) [Khizar] (1:10)
DO: run `python3 demo_breakeven.py` (about 40 seconds) and talk while it prints
SAY:
Now the question you're probably asking: does this help with real tools?
This demo runs the same task twice. Same agent, same guesser. The only thing we change is how fast the tools are.
With slow tools, about two seconds each: 14 seconds down to 9.5. That's 32 percent faster.
With fast tools, about a fifth of a second: 8.2 down to 7.7. Only 6 percent.
Why? We can only save the time a tool takes. If the tool is already fast, there's almost nothing to save.

KEY POINTS
- Slow tools: 32% faster
- Fast tools: 6% faster
- Same agent, same guesser, only tool speed changes
- We can only save the time a tool takes

### 11 of 13: What about a real AI agent? (full deck #17) [Khizar] (1:05)
SAY:
Now a real AI agent, not a scripted one: Gemini Pro.
On fast, real tools, we got 0.98 times. In other words, no gain.
We expected that. The agent takes about three and a half seconds to think. A fast tool takes about four tenths of a second. That's only about 2 percent of the time.
But the same agent on slower tools got 1.09 times. About a second and a half saved on every run, and that's unlikely to be luck.
So the more time a tool takes, the more we can save.
One more thing. On fast tools, something else helped much more: when the agent asked for two tools at once, we answered both together instead of one at a time. That made it 1.52 times faster.
Our real-agent tests are small, and the slower tools are simulated, matched to real page loads that take about two seconds.

KEY POINTS
- Real Pro agent, fast real tools: 0.98x (no gain)
- Why: tool is about 2% of the agent's time
- Same agent, slower tools: 1.09x (about 1.5 s saved per run)
- Answering two requests together: 1.52x faster
- Small tests; slower tools are simulated

---

## BOTH

### 12 of 13: What to remember (full deck #19) [Momin and Khizar] (0:30)
SAY (Momin):
Three things to remember.
One: it helps when tools take time.
SAY (Khizar):
Two: the guesser matters. A small language model works on tasks it has never seen, and simple rules don't.
Three: the obvious safety check isn't enough. You need an approved-website list. And in all our attack tests, nothing risky ever ran early.
SAY (both):
Thank you. We're happy to take questions.

KEY POINTS
- It helps when tools take time
- The guesser matters
- The obvious safety check isn't enough

### 13 of 13: Thank you (full deck #20) [Both]
Leave it up for questions.

---

## Numbers to keep in your head
| Thing | Number |
|---|---|
| Waiting in the demo task | almost half (6.5 of 14 seconds) |
| Demo task | 14 seconds to 9.5 seconds (32% faster) |
| New tasks (12 hidden tasks, 675 runs) | best possible 1.27x, Gemini 1.13x, hand-written rules 1.04x |
| Right on brand-new tasks | Gemini 88%, rules 27%, learned patterns 24% |
| Attacker's website fetched | 10 of 10 with no check, 10 of 10 with "only what it has seen", 0 of 10 with the approved-website list |
| Real Pro agent, fast real tools | 0.98x |
| Same agent, slower tools | 1.09x (about 1.5 seconds saved per run) |
| Answering two requests together | 1.52x faster |
| Demo 3 | slow tools 32% faster, fast tools 6% faster |

## Three questions you will probably get
**Does it help on real tools?** Not on fast ones: 0.98x with a real Pro agent, because the tool is only about 2% of the agent's
time. On slower tools it got 1.09x. The more time a tool takes, the more we save. Demo 3 shows it.

**Why simulated tools?** So we could control the speed. We checked: real full-page Wikipedia loads took about 2 seconds, which
is inside the 1 to 3 seconds we simulated.

**Is 12 runs enough?** No, and we say so. It's too small to see a 2 percent effect. The slower-tools result has 30 pairs of runs.

## If you lose your place
Say the rule of thumb: "we save the time a tool takes, as long as the agent is still thinking while it runs." Then move on.
