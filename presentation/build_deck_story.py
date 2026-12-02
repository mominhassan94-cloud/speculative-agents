"""Builds presentation/Speculative-Agents-Story.pptx: the 13-slide "journey" version for the 10-minute talk.

Reuses the helpers and slides 1 to 5 (title, problem, idea, timeline, Demo 1) and the thank-you slide from
build_deck_template.py, and adds the journey slides. Needs the Slidesgo template (see build_deck_template.py).

    TEMPLATE="/path/to/Tech Trends 2026 by Slidesgo.pptx" python presentation/build_deck_story.py
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = open(os.path.join(_HERE, "build_deck_template.py")).read()
_HEAD = _SRC.split("# ---- 1. title")[0]
_ONE_TO_FIVE = "# ---- 1. title" + _SRC.split("# ---- 1. title")[1].split("# ---- 6. safety rules")[0]
_THANKS = "# ---- 20. thanks" + _SRC.split("# ---- 20. thanks")[1].split("# ---- 21. appendix")[0]

exec(_HEAD)
OUT = os.path.join(HERE, "Speculative-Agents-Story.pptx")   # gitignored: built from the Slidesgo template
exec(_ONE_TO_FIVE)

# ---- 5b. architecture ------------------------------------------------------------------------
NA = ("Here is what we actually built. It is all Python, with Google's Gemini SDK, and we wrote our own agent loop instead of "
      "using a framework. There are four pieces. The agent decides what to do next: a real Gemini Pro model, or a scripted one "
      "so tests are repeatable. The runtime sits between the agent and the tools: it runs the real calls, holds the saved answers "
      "and enforces the safety rules. The guesser watches each result and proposes the next call: hand-written rules, learned "
      "patterns, or the small Gemini Flash-Lite model. And the tools: 14 simulated ones, like flights, hotels, email and web "
      "search, plus real weather and Wikipedia. Around it all is a test harness that runs 26 tasks and logs every call and timing.")
s = slide_with(CONTENT_L, "Under the hood", NA)


def part(x, y, w, h, head, body, fill, line=None, fg=None):
    rect(s, x, y, w, h, fill, radius=0.06, line=line)
    tb(s, x + 0.15, y + 0.12, w - 0.3, 0.3, head, size=13.5, bold=True, color=fg or INK)
    tb(s, x + 0.15, y + 0.48, w - 0.3, h - 0.55, body, size=10.5, color=fg or MUTE)


part(0.5, 1.4, 2.4, 1.45, "Agent", "Decides the next step.\nGemini Pro, or a scripted agent for repeatable tests.", INK, fg=WHITE)
part(3.8, 1.4, 2.4, 1.45, "Runtime", "Runs tool calls, saves early answers, enforces the safety rules.", WHITE, line=VIOLET)
part(7.1, 1.4, 2.4, 1.45, "Tools", "14 simulated tools (flights, hotels, email, web) plus real weather and Wikipedia.", WHITE, line=LIGHT)
part(3.8, 3.35, 2.4, 1.35, "Guesser", "Proposes the next call: rules, learned patterns, or Gemini Flash-Lite.", VIOLET, fg=WHITE)
arrow(s, 2.9, 1.95, 3.8, 1.95)
arrow(s, 3.8, 2.4, 2.9, 2.4)
arrow(s, 6.2, 1.95, 7.1, 1.95)
arrow(s, 7.1, 2.4, 6.2, 2.4)
arrow(s, 5.0, 3.35, 5.0, 2.85)
tb(s, 2.9, 1.65, 0.9, 0.25, "asks", size=10, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 2.9, 2.48, 0.9, 0.25, "answer", size=10, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 6.2, 1.65, 0.9, 0.25, "runs", size=10, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 6.2, 2.48, 0.9, 0.25, "result", size=10, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 5.1, 2.98, 1.4, 0.25, "next-call guess", size=10, color=MUTE)
part(7.1, 3.35, 2.4, 1.35, "Test harness", "26 tasks. Logs every call, guess and timing to files we analyze.", LIGHT)
tb(s, 0.5, 3.45, 3.0, 1.2, [("Built with", {"size": 12, "bold": True, "color": VIOLET}),
                            ("Python, Google's Gemini SDK, and our own agent loop (no agent framework).", {"size": 11.5})])

# ---- 6. the journey --------------------------------------------------------------------------
N6 = ("So how did we get here? We built this in six steps, and each step answered a question the last one raised. One: a simple "
      "agent with fake tools, so we had a baseline to beat. Two: the speculative tool caller, which guesses the next tool and "
      "starts it early. Three: we made it safe. Four: we made the guesser smarter, from hand-written rules to a small Gemini "
      "model. Five: we tried it on a real agent with real tools, and it did not help on fast tools. Six: so we went after the "
      "agent's own turns. The rest of the talk walks through steps three to six.")
s = slide_with(CONTENT_R, "How we built it", N6)
steps = [("1", "A simple agent", "Fake tools with built-in delays. Our baseline."),
         ("2", "Guess early", "Guess the next tool and run it early. 32% faster in the demo."),
         ("3", "Make it safe", "Only safe tools, exact matches. Then we attacked it."),
         ("4", "A smarter guesser", "From hand-written rules to a small Gemini model."),
         ("5", "Real agent, real tools", "Does it still help? Not on fast tools."),
         ("6", "Fewer turns", "The agent's own turns cost more than the tools.")]
block(s, 0.95, 2.19, 7.8, 0.04, GREY)
for i, (n, h, d) in enumerate(steps):
    x = 0.5 + i * 1.55
    oval(s, x + 0.45, 1.95, 0.5, VIOLET if i in (2, 3, 4, 5) else BLUE)
    tb(s, x + 0.45, 1.95, 0.5, 0.5, n, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x, 2.65, 1.4, 0.6, h, size=12.5, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, 3.3, 1.4, 1.2, d, size=10.5, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 0.5, 4.75, 9, 0.4, "Each step answered a question the last step raised.", size=14, bold=True, color=VIOLET)

# ---- 7. safety -------------------------------------------------------------------------------
N7 = ("Step three: keeping it safe. We set three rules. Only tools that just read information run early, so you can't pre-fire a "
      "booking or an email. We only use a guess if it matches the real request exactly. And we skip guesses the guesser isn't "
      "confident about. Then we attacked it with a guesser that tried to book and send things. In all of those runs, nothing "
      "risky ran early. We also found that one obvious safety check, only guess things the agent has already seen, is not enough: "
      "a fake attacker website in the search results got through. An approved-website list fixed it.")
s = slide_with(CONTENT_L, "Step 3: keeping it safe", N7)
for i, (n, h, d) in enumerate([("1", "Only safe tools run early", "Reading is fine. Booking or sending never runs early."),
                               ("2", "Use a guess only if it's exact", "If anything differs from the real request, throw it away."),
                               ("3", "Skip unsure guesses", "If the guesser isn't confident, start nothing.")]):
    y = 1.4 + i * 1.2
    oval(s, 0.5, y + 0.1, 0.5, BLUE)
    tb(s, 0.5, y + 0.1, 0.5, 0.5, n, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 1.2, y, 4.2, 0.35, h, size=14, bold=True)
    tb(s, 1.2, y + 0.38, 4.2, 0.7, d, size=11.5, color=MUTE)
stat(s, 6.0, 1.4, 3.5, "0 of 624", "attack runs where anything risky ran early", color=BLUE, size=36)
rect(s, 6.0, 3.1, 3.5, 1.75, WHITE, line=LIGHT)
tb(s, 6.2, 3.2, 3.1, 0.3, "One lesson", size=12, bold=True, color=VIOLET)
tb(s, 6.2, 3.55, 3.1, 1.25, "\"Only use what the agent has seen\" wasn't enough: a fake attacker website got through. An approved-website list stopped it.",
   size=11, color=MUTE)

# ---- 8. smarter guesser ----------------------------------------------------------------------
N8 = ("Step four: a smarter guesser. Our first guesser was hand-written rules. It only worked on the tasks we wrote it for. Next "
      "we tried patterns learned from past runs, and it had the same problem. So we tried a small Gemini model. We tested all of "
      "them on 12 tasks they had never seen. Rules got 1.04 times faster, learned patterns 1.03, and Gemini 1.13. The best "
      "possible, with a perfect guesser, is 1.27. So Gemini gets about half of what is possible, on tasks it had never seen. "
      "It picks the exact next tool 88 percent of the time. Rules manage 27.")
s = slide_with(CONTENT_L, "Step 4: a smarter guesser", N8)
pic(s, "guessers.png", 0.5, 1.3, scale=1.15)
tb(s, 0.5, 5.0, 5.3, 0.4, "How much faster, on 12 tasks the guessers had never seen (675 runs). The agent is scripted.", size=9.5, color=MUTE)
bullets(s, 6.1, 1.5, 3.4, 3.4, ["Hand-written rules and learned patterns only worked on the tasks they were built for.",
                                 "A small Gemini model works on new tasks: it picks the exact next tool 88% of the time (rules: 27%).",
                                 "It gets about half of the best possible speedup."], size=12, space=10)

# ---- 9. real agent ---------------------------------------------------------------------------
N9 = ("Step five: the reality check. Would it still help with a real agent and real tools? With a scripted agent on real tools "
      "we got 1.08 times. But with a real Gemini Pro agent on fast real tools, we got 0.98. No gain. We expected that. The agent "
      "takes about three and a half seconds to think, and a fast tool takes about four tenths of a second. That is only about "
      "2 percent of the time. The same agent on slower tools got 1.09 times, about a second and a half saved per run. So hiding "
      "tool time only helps when tools take time. Our real-agent tests are small, and the slower tools are simulated, matched to "
      "real page loads that take about two seconds.")
s = slide_with(CONTENT_L, "Step 5: a real agent, real tools", N9)
pic(s, "ladder.png", 0.4, 1.3, scale=1.0)
tb(s, 0.5, 4.85, 5.8, 0.5, "How much faster with our idea. The slower tools are simulated, matched to real page loads (about 2 s).", size=9.5, color=MUTE)
tb(s, 6.6, 1.4, 3.0, 0.35, "It depends on the tool", size=13, bold=True)
bullets(s, 6.6, 1.9, 3.0, 3.0, ["Scripted agent: 1.08x.", "Real Pro agent, fast tools: 0.98x. No gain.",
                                 "Real Pro agent, slower tools: 1.09x.",
                                 "Why: a fast tool is only about 2% of the agent's time."], size=12, space=9)

# ---- 10. fewer turns -------------------------------------------------------------------------
N10 = ("Step six: so where does the time go? In the agent's own turns. Each box here is one step where the Pro agent thinks, about "
       "three and a half seconds. At first, our Pro run took five turns and 16.9 seconds. Then we noticed the agent asks for two "
       "tools at once, but we only answered one, which cost an extra turn. Answering both together cut it to three turns and 11.2 "
       "seconds. That is 1.52 times faster, with no guessing at all. Then we tried turn-skipping: we guess the agent's next "
       "tools, run them, and show the results early, so the agent can skip a turn. That got it to two turns and a bit faster "
       "again, but that test is small. The lesson: cutting a turn saves far more than hiding a fast tool.")
s = slide_with(CONTENT_R, "Step 6: fewer turns", N10)
rows = [("At first: 5 agent turns, 16.9 seconds", 5, GREY, 1.45), ("Answer both requests together: 3 turns, 11.2 seconds (1.52x faster)", 3, VIOLET, 2.55),
        ("Turn-skipping: 2 turns (a bit faster again, small test)", 2, BLUE, 3.65)]
for label, n, col, y in rows:
    tb(s, 0.5, y - 0.33, 9, 0.3, label, size=12, bold=True)
    for k in range(n):
        rect(s, 0.5 + k * 1.0, y, 0.9, 0.55, col, radius=0.08)
        tb(s, 0.5 + k * 1.0, y, 0.9, 0.55, "turn", size=11, bold=True, color=WHITE if col != GREY else INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.5, 4.5, 9, 0.7, "Each box is one step where the agent thinks (about 3.5 seconds). Cutting a turn saves far more than hiding a fast tool call (about 0.4 seconds).",
   size=12.5, bold=True, color=VIOLET)

# ---- 11. takeaways ---------------------------------------------------------------------------
N11 = ("Three things we learned. One: starting the next tool early helps when tools take time, 1.13 times on new tasks and 1.09 "
       "with a real Pro agent on slower tools. Two: on fast tools, the agent's own turns cost more than the tools, so answering "
       "requests together was the bigger win, 1.52 times. Three: a small language model is a good guesser, simple rules aren't, "
       "and safety needs real checks, not just the obvious one. Our tests are small and the slower tools are simulated, and we "
       "say so. Thank you, we're happy to take questions.")
s = slide_with(CONTENT_L, "What we learned", N11)
tk = [("1", "Guessing early helps when tools take time", "1.13x on new tasks. 1.09x with a real Pro agent on slower tools."),
      ("2", "On fast tools, the agent's own turns cost more", "Answering requests together made a Pro run 1.52x faster."),
      ("3", "A small language model is a good guesser", "Rules didn't carry over to new tasks. Gemini did. Safety needs real checks, like an approved-website list.")]
for i, (n, h, d) in enumerate(tk):
    y = 1.45 + i * 1.12
    oval(s, 0.5, y + 0.05, 0.6, VIOLET)
    tb(s, 0.5, y + 0.05, 0.6, 0.6, n, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 1.35, y, 8.1, 0.4, h, size=17, bold=True)
    tb(s, 1.35, y + 0.42, 8.1, 0.6, d, size=12, color=MUTE)
tb(s, 0.5, 4.85, 9, 0.45, "Our tests are small, and the slower tools are simulated.", size=12.5, bold=True, color=VIOLET)

# ---- 12. thanks ------------------------------------------------------------------------------
exec(_THANKS)

prs.save(OUT)
print("wrote", OUT, "with", len(prs.slides), "slides")
