# The story version: 13 slides, about 9:00 (read it line by line)

File: `Speculative-Agents-Story.pptx` (13 slides, nothing hidden). The full 21-slide deck stays as backup for questions.
The talk follows how we actually built it: a simple agent, then guessing early, then safety, a smarter guesser, a real
agent, and fewer turns. One main number per slide. Each line is one breath. **KEY POINTS** are your cue.

## Who presents which slide
| # | Slide | Who | Time |
|---|---|---|---|
| 1 | Title | **Momin** | 0:20 |
| 2 | Agents wait on tools | **Momin** | 0:40 |
| 3 | The idea: guess early | **Momin** | 0:45 |
| 4 | Where the time goes | **Momin** | 0:40 |
| 5 | Demo 1 (live: `python3 demo.py`) | **Momin** | 1:00 |
| 6 | Under the hood (architecture) | **Momin** | 0:45 |
| 7 | How we built it (the six steps) | **Momin** | 0:45 |
| | *handoff: "Khizar will take you through the steps."* | | |
| 8 | Step 3: keeping it safe | **Khizar** | 0:50 |
| 9 | Step 4: a smarter guesser | **Khizar** | 0:50 |
| 10 | Step 5: a real agent, real tools | **Khizar** | 0:55 |
| 11 | Step 6: fewer turns | **Khizar** | 0:55 |
| 12 | What we learned | **Both** (Momin says 1, Khizar says 2 and 3, then both say thanks) | 0:35 |
| 13 | Thank you / questions | **Both** | |

Momin about 4:55, Khizar about 3:30, together 0:35.

## Words we use (say them the same way every time)
- **guesser** = the small, fast AI that guesses the agent's next tool
- **"safe to run early"** = the tool only reads information (no booking, no emailing) and the guess is confident
- **approved-website list** = the safety check that only allows known, trusted websites
- **"our idea"** = guess the next tool and start it early
- **turn** = one step where the agent thinks

---

## MOMIN

### 1: Title [0:20]
SAY:
Hi, we're Team The Mockingducks: Momin and Khizar.
Our project is about making AI agents faster.
The idea in one line: guess the agent's next tool, and start it early.
We'll show how we built it, step by step, and what we found.

### 2: Agents wait on tools [0:40]
SAY:
An AI agent works in steps. It thinks, uses a tool, waits for the answer, and then thinks again.
Here is one real task from our demo: comparing flight prices.
The dark boxes are the agent just waiting for a tool. Add them up, and it's almost half the time: 6.5 seconds out of 14.
Here's the key point. The agent's next step is often easy to guess.
For example, after searching flights, it will almost always look up the price of each flight next.
So what if we start that lookup early, before the agent even asks?

KEY POINTS
- Think, use a tool, wait, repeat
- Almost half the time is waiting
- The next tool is often easy to guess

### 3: The idea: guess early [0:45]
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

### 4: Where the time goes [0:40]
SAY:
Same task, two timelines.
The top row is the normal agent: 14 seconds. The bottom row is with our idea: 9.5 seconds.
The purple bars are the price lookups, already running while the agent is still thinking.
The very first step can't be guessed, so that one still waits.
The rule of thumb: we save the time a tool takes, as long as the agent is still thinking while it runs.

KEY POINTS
- 14 seconds vs 9.5 seconds
- Purple = lookups already running
- Rule of thumb: we save the time a tool takes

### 5: Demo 1 [1:00]
DO: run `python3 demo.py` (about 25 seconds) and talk while it prints
SAY:
Let me show this running. It's the same flight task.
First, the normal agent. Notice each price lookup waits its full three seconds.
Now with our idea. After the search, the lookups are already done by the time the agent asks, so each step takes half as long.
Fourteen seconds down to nine and a half. And the last two lines: same calls, same answer.
The tool delays here are simulated, so this shows the idea, not a benchmark.

KEY POINTS
- Normal: 14.0 s. With our idea: 9.5 s
- Same calls, same answer
- Delays are simulated

### 6: Under the hood [0:45]
SAY:
Here's what we actually built.
It's all Python, with Google's Gemini SDK. We wrote our own agent loop instead of using a framework.
There are four pieces.
The agent decides what to do next: a real Gemini Pro model, or a scripted one so tests are repeatable.
The runtime sits between the agent and the tools. It runs the calls, saves early answers, and enforces the safety rules.
The guesser watches each result and proposes the next call: rules, learned patterns, or the small Gemini Flash-Lite model.
And the tools: 14 simulated ones, like flights, hotels, email and web search, plus real weather and Wikipedia.
Around it all, a test harness runs 26 tasks and logs every call and timing.

KEY POINTS
- Python, Gemini SDK, our own agent loop
- Agent, runtime, guesser, tools
- 14 simulated tools plus real weather and Wikipedia
- Harness: 26 tasks, everything logged

### 7: How we built it [0:45]
SAY:
So how did we get here? We built this in six steps, and each step answered a question the last one raised.
One: a simple agent with fake tools, so we had a baseline to beat.
Two: guessing early, which you just saw.
Three: we made it safe. Four: we made the guesser smarter.
Five: we tried a real agent with real tools. Six: we went after the agent's own turns.
Khizar will take you through steps three to six.

KEY POINTS
- Six steps, each answers a question from the one before
- Steps 1 and 2 done; Khizar takes 3 to 6

**HANDOFF:** "Khizar will take you through the steps."

---

## KHIZAR

### 8: Step 3: keeping it safe [0:50]
SAY:
Step three: keeping it safe. We set three rules.
Only tools that just read information run early. You can't pre-fire a booking or an email.
We only use a guess if it matches the real request exactly.
And we skip any guess the guesser isn't confident about.
Then we attacked it with a guesser that tried to book and send things. In 624 attack runs, nothing risky ever ran early.
We also learned something. One obvious check, only guess things the agent has already seen, was not enough.
A fake attacker website in the search results got through. An approved-website list stopped it.

KEY POINTS
- Three rules: read-only, exact match, skip unsure guesses
- 0 of 624 attack runs ran anything risky
- Lesson: "only what it has seen" wasn't enough; an approved-website list was

### 9: Step 4: a smarter guesser [0:50]
SAY:
Step four: a smarter guesser. Our first guesser was hand-written rules. It only worked on the tasks we wrote it for.
We tried patterns learned from past runs. Same problem.
Then a small Gemini model. We tested all of them on 12 tasks they had never seen.
Rules got 1.04 times faster, learned patterns 1.03, and Gemini 1.13.
The best possible, with a perfect guesser, is 1.27. So Gemini gets about half of what's possible, on tasks it had never seen.

KEY POINTS
- Rules 1.04x, learned patterns 1.03x, Gemini 1.13x
- Best possible 1.27x
- Tested on 12 tasks it had never seen

### 10: Step 5: a real agent, real tools [0:55]
SAY:
Step five: the reality check. Would it still help with a real agent and real tools?
With a scripted agent on real tools we got 1.08 times.
But with a real Gemini Pro agent on fast real tools, we got 0.98. No gain.
We expected that. The agent takes about three and a half seconds to think. A fast tool takes four tenths of a second. That's about 2 percent of the time.
The same agent on slower tools got 1.09 times, about a second and a half saved per run.
So hiding tool time only helps when tools take time.
Our real-agent tests are small, and the slower tools are simulated.

KEY POINTS
- Scripted agent 1.08x; real Pro, fast tools 0.98x (no gain); real Pro, slower tools 1.09x
- Why: a fast tool is about 2% of the agent's time
- Small tests; slower tools simulated

### 11: Step 6: fewer turns [0:55]
SAY:
Step six: so where does the time go? In the agent's own turns.
Each box is one step where the Pro agent thinks, about three and a half seconds.
At first, our Pro run took five turns and 16.9 seconds.
Then we noticed the agent asks for two tools at once, but we only answered one. That cost an extra turn.
Answering both together cut it to three turns and 11.2 seconds. That's 1.52 times faster, with no guessing at all.
Then we tried turn-skipping: guess the agent's next tools, run them, and show the results early so the agent can skip a turn.
That got it to two turns and a bit faster again, but that test is small.
The lesson: cutting a turn saves far more than hiding a fast tool.

KEY POINTS
- 5 turns (16.9 s) to 3 turns (11.2 s): 1.52x faster
- Turn-skipping: 2 turns, a bit faster, small test
- Cutting a turn saves far more than hiding a fast tool

---

## BOTH

### 12: What we learned [0:35]
SAY (Momin):
Three things we learned.
One: guessing early helps when tools take time.
SAY (Khizar):
Two: on fast tools, the agent's own turns cost more, so answering requests together was the bigger win.
Three: a small language model is a good guesser, simple rules aren't, and safety needs real checks.
Our tests are small, and the slower tools are simulated.
SAY (both):
Thank you. We're happy to take questions.

### 13: Thank you [Both]
Leave it up for questions.

---

## Numbers to keep in your head
| Thing | Number |
|---|---|
| Waiting in the demo task | almost half (6.5 of 14 seconds) |
| Demo | 14 seconds to 9.5 seconds (32% faster) |
| Attack runs where anything risky ran early | 0 of 624 |
| Guessers on 12 new tasks | rules 1.04x, learned patterns 1.03x, Gemini 1.13x, best possible 1.27x |
| Right on brand-new tasks | Gemini 88%, rules 27% |
| Real Pro agent, fast real tools | 0.98x |
| Real Pro agent, slower tools | 1.09x (about 1.5 seconds saved per run) |
| Answering two requests together | 1.52x faster (5 turns, 16.9 s to 3 turns, 11.2 s) |
| Turn-skipping | a bit faster again (1.07x), small test |

## Three questions you will probably get
**Did you use an agent framework?** No. We wrote the agent loop and runtime ourselves in Python (`agent.py`, `runtime.py`), using Google's Gemini SDK for the models.

**Does it help on real tools?** Not on fast ones: 0.98x with a real Pro agent, because the tool is only about 2% of the agent's
time. On slower tools it got 1.09x. Fewer turns helped more: 1.52x.

**Why simulated tools?** So we could control the speed. We checked: real full-page Wikipedia loads took about 2 seconds, which
is inside the 1 to 3 seconds we simulated.

**Is it enough runs?** No, and we say so. The real-agent tests are small. The guesser comparison used 12 new tasks and 675 runs.

## Backup (not in the talk)
The full 21-slide deck (`Speculative-Agents-Slidesgo.pptx` or the PDF) has the extra evidence: the safety demo, the "why fast
tools gain little" demo, the heatmap, the formula, the confidence results and the ten hypotheses.
