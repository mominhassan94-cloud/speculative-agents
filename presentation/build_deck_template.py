"""Builds presentation/Speculative-Agents-Slidesgo.pptx on the Slidesgo "Tech Trends 2026" template (python-pptx).

    TEMPLATE="/path/to/Tech Trends 2026 by Slidesgo.pptx" python presentation/build_deck_template.py

Needs python-pptx. Charts come from make_charts.py (presentation/charts/). The template's own layouts supply the
backgrounds; its Thanks layout keeps the Slidesgo/Freepik credit as the template licence requires.
All numbers are from workspace/VERDICTS.md.
"""
import json
import os

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.environ.get("TEMPLATE") or os.path.expanduser("~/Downloads/Tech Trends 2026 by Slidesgo.pptx")
OUT = os.path.join(HERE, "Speculative-Agents-Slidesgo.pptx")   # gitignored: built from the Slidesgo template
CH = os.path.join(HERE, "charts")
SIZES = json.load(open(os.path.join(CH, "sizes.json")))

INK, MUTE = RGBColor(0x22, 0x22, 0x22), RGBColor(0x55, 0x5B, 0x66)
VIOLET, BLUE = RGBColor(0x7B, 0x61, 0xE0), RGBColor(0x3F, 0x86, 0xF0)
GREY, LIGHT, RED = RGBColor(0xC4, 0xC8, 0xD0), RGBColor(0xE6, 0xE8, 0xEE), RGBColor(0xC0, 0x39, 0x2B)
WHITE, TERM = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x1E, 0x1E, 0x24)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Arial"

prs = Presentation(TEMPLATE)
lst = prs.slides._sldIdLst
for sid in list(lst):                       # drop the template's sample slides, keep its layouts and master
    prs.part.drop_rel(sid.rId)
    lst.remove(sid)
L = prs.slide_layouts
TITLE_L, CONTENT_L, CONTENT_R, THANKS_L = L[0], L[14], L[4], L[18]


# ---- helpers ---------------------------------------------------------------------------------
def style(run, size, bold=False, color=INK, italic=False, name=FONT):
    run.font.name, run.font.size, run.font.bold, run.font.italic = name, Pt(size), bold, italic
    run.font.color.rgb = color


def tb(slide, x, y, w, h, text, size=12, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=FONT):
    """Text box. `text` is a string, or a list of (string, {opts}) paragraphs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = text if isinstance(text, list) else [(text, {})]
    for i, (s, o) in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = o.get("align", align)
        r = p.add_run()
        r.text = s
        style(r, o.get("size", size), o.get("bold", bold), o.get("color", color), name=o.get("name", name))
        if "space" in o:
            p.space_after = Pt(o["space"])
    return box


def bullets(slide, x, y, w, h, items, size=12, color=INK, space=6):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, s in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = s
        style(r, size, False, color)
        p.space_after = Pt(space)
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.2))))
        pPr.set("indent", str(-int(Inches(0.2))))
        bu = etree.SubElement(pPr, qn("a:buChar"))
        bu.set("char", "•")
    return box


def rect(slide, x, y, w, h, fill, radius=0.05, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.5)
    shp.shadow.inherit = False
    return shp


def block(slide, x, y, w, h, fill):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def oval(slide, x, y, d, fill):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def arrow(slide, x1, y1, x2, y2, color=MUTE):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(1.5)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    return c


def pic(slide, name, x, y, scale=1.0, w=None):
    pw, ph = SIZES[name]
    wi = w if w else pw / 220 * scale
    hi = wi * ph / pw
    slide.shapes.add_picture(os.path.join(CH, name), Inches(x), Inches(y), Inches(wi), Inches(hi))
    return wi, hi


def stat(slide, x, y, w, big, label, color=INK, size=34, lh=0.9):
    tb(slide, x, y, w, size / 72 * 1.25, big, size=size, bold=True, color=color)
    tb(slide, x, y + size / 72 * 1.3, w, lh, label, size=11, color=MUTE)


def terminal(slide, x, y, w, h, lines, size=10.5):
    rect(slide, x, y, w, h, TERM, radius=0.03)
    col = {"o": VIOLET, "t": BLUE, "r": RGBColor(0xF0, 0x70, 0x60), "g": RGBColor(0x9A, 0xA0, 0xAE)}
    box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.15), Inches(w - 0.4), Inches(h - 0.3))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (s, k) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = s if s else " "
        style(r, size, bold=k in ("o", "t", "r"), color=col.get(k, WHITE), name="Courier New")
    return box


def pill(slide, x, y, w, s):
    rect(slide, x, y, w, 0.36, TERM, radius=0.2)
    tb(slide, x + 0.15, y, w - 0.3, 0.36, s, size=12, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, name="Courier New")


def gantt(slide, x0, y, blocks, scale, h=0.36):
    for a, d, kind, label in blocks:
        fill = {"think": LIGHT, "tool": INK, "early": VIOLET}[kind]
        block(slide, x0 + a * scale, y, d * scale - 0.03, h, fill)
        if label:
            tb(slide, x0 + a * scale, y, d * scale - 0.03, h, label, size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE)


def slide_with(layout, title, notes, size=22, align=None):
    s = prs.slides.add_slide(layout)
    for ph in s.placeholders:
        if ph.placeholder_format.idx == 0:
            ph.text_frame.text = title.upper()
            for p in ph.text_frame.paragraphs:
                if align and layout is not CONTENT_R:
                    p.alignment = align
                for r in p.runs:
                    r.font.name, r.font.size, r.font.bold = FONT, Pt(size), False
                    r.font.color.rgb = INK
    s.notes_slide.notes_text_frame.text = notes
    return s


def card(slide, x, y, w, h, head, body, hs=13, bs=11):
    rect(slide, x, y, w, h, CARD, radius=0.04, line=LIGHT)
    tb(slide, x + 0.2, y + 0.15, w - 0.4, 0.5, head, size=hs, bold=True)
    tb(slide, x + 0.2, y + 0.15 + 0.5, w - 0.4, h - 0.8, body, size=bs, color=MUTE)


# ---- 1. title --------------------------------------------------------------------------------
s = prs.slides.add_slide(TITLE_L)
for ph in s.placeholders:
    i = ph.placeholder_format.idx
    if i == 0:
        ph.left, ph.top, ph.width, ph.height = Inches(0.9), Inches(1.7), Inches(4.4), Inches(0.9)
        ph.text_frame.text = "SPECULATIVE AGENTS"
        for r in ph.text_frame.paragraphs[0].runs:
            style(r, 24, True)
    elif i == 1:
        ph.left, ph.top, ph.width, ph.height = Inches(0.9), Inches(2.5), Inches(4.2), Inches(1.6)
        tf = ph.text_frame
        tf.text = "Guess the next tool call, start it early"
        for r in tf.paragraphs[0].runs:
            style(r, 15, False, INK)
        for extra in ("CSE 289 · Team The Mockingducks", "Momin Hassan and Khizar Juma"):
            p = tf.add_paragraph()
            r = p.add_run()
            r.text = extra
            style(r, 11, False, MUTE)
    elif i == 2:
        ph.text_frame.text = "2026"
        for r in ph.text_frame.paragraphs[0].runs:
            r.font.name = FONT
s.notes_slide.notes_text_frame.text = (
    "Quick intro. We are Team The Mockingducks. The project is about making AI agents faster by not letting them sit idle "
    "while a tool runs. The idea in one line: guess the agent's next tool call and start it early. Today we show that it works "
    "in controlled tests, where it stops working, and whether it stays safe.")

# ---- 2. problem ------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Agents wait on tools", (
    "Here is the problem. This is one task from our demo: compare flight prices. The agent thinks, calls a tool, waits, thinks "
    "again. The dark blocks are the agent just waiting: 6.5 of 14 seconds, almost half. Nothing is wrong with the agent; the tools "
    "take time. The key observation is that the next step is often predictable: after a search returns flights, the agent will "
    "almost certainly look up each fare. Honesty point: the tool delays in this demo are simulated. Earlier work, for example PASTE, "
    "reports up to 43.5 percent lower task time when tools are slow."))
tb(s, 0.5, 1.3, 9, 0.3, "One task from our demo: compare nonstop flights, 4 tool calls (tool delays are simulated)", size=11, color=MUTE)
G = 0.64
base = [(0, 1.5, "think", ""), (1.5, 2, "tool", "search"), (3.5, 1.5, "think", ""), (5, 1.5, "tool", "fare"), (6.5, 1.5, "think", ""),
        (8, 1.5, "tool", "fare"), (9.5, 1.5, "think", ""), (11, 1.5, "tool", "fare"), (12.5, 1.5, "think", "")]
gantt(s, 0.5, 1.7, base, G)
tb(s, 0.5, 2.1, 1, 0.25, "0 s", size=10, color=MUTE)
tb(s, 0.5 + 14 * G - 1, 2.1, 1, 0.25, "14.0 s", size=10, color=MUTE, align=PP_ALIGN.RIGHT)
block(s, 0.5, 2.55, 0.16, 0.16, LIGHT)
tb(s, 0.75, 2.5, 2, 0.25, "agent thinking", size=11, color=MUTE)
block(s, 2.5, 2.55, 0.16, 0.16, INK)
tb(s, 2.75, 2.5, 3.5, 0.25, "agent idle, waiting for a tool", size=11, color=MUTE)
stat(s, 0.5, 3.1, 2.8, "46%", "of the run (6.5 of 14 s) is pure waiting", color=VIOLET, size=44)
bullets(s, 3.6, 3.2, 5.9, 1.9, ["An agent loops: ask the model, run a tool, wait, ask again.",
                                 "While the tool runs, the agent can't do anything else.",
                                 "But the next step is often predictable: a search returns five links and the agent opens the first."], size=13)
tb(s, 0.5, 5.15, 9, 0.25, "Related work (PASTE, arXiv 2603.18897) reports up to 43.5% lower task time on workloads with slow tools.",
   size=9.5, color=MUTE)

# ---- 3. the idea -----------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Run the likely next call early", (
    "This is the whole idea. After every tool result we run a small, fast model on the side. It guesses what the agent will call "
    "next. If that call is read-only and the guesser is confident, we start it right away in the background and cache the result. "
    "Later, when the agent makes its real call: if the tool and arguments match exactly, we hand back the cached result instantly; "
    "if not, we throw the guess away and run the real call as normal. The agent never sees our guesses, so its reasoning and answers "
    "are unchanged. Only the waiting shrinks."))
rect(s, 0.5, 1.45, 2.0, 0.85, INK)
tb(s, 0.62, 1.45, 1.8, 0.85, "A tool result comes back to the agent", size=12, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 2.85, 1.45, 2.3, 0.85, WHITE, line=VIOLET)
tb(s, 2.97, 1.45, 2.1, 0.85, "A small, fast model guesses the next call", size=12, bold=True, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 5.5, 1.45, 1.9, 0.85, BLUE)
tb(s, 5.6, 1.45, 1.7, 0.85, "Read-only and confident?", size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 7.75, 1.45, 1.75, 0.85, VIOLET)
tb(s, 7.82, 1.45, 1.6, 0.85, "Start it now, cache the result", size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 2.5, 1.875, 2.85, 1.875)
arrow(s, 5.15, 1.875, 5.5, 1.875)
arrow(s, 7.4, 1.875, 7.75, 1.875)
tb(s, 7.4, 1.55, 0.4, 0.25, "yes", size=10, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 5.5, 2.38, 1.9, 0.25, "no: do nothing", size=10.5, color=MUTE, align=PP_ALIGN.CENTER)
tb(s, 0.5, 2.5, 4.5, 0.3, "This runs in the background, while the agent is still thinking.", size=11, color=MUTE)
rect(s, 0.5, 3.6, 2.3, 0.85, LIGHT)
tb(s, 0.62, 3.6, 2.1, 0.85, "The agent makes its real call", size=12.5, bold=True, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 3.5, 3.15, 3.6, 0.8, BLUE)
tb(s, 3.62, 3.15, 3.4, 0.8, "Same tool and arguments: hand back the cached result, no waiting", size=11.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 3.5, 4.15, 3.6, 0.8, GREY)
tb(s, 3.62, 4.15, 3.4, 0.8, "Anything else: throw the guess away, run the real call as normal", size=11.5, bold=True, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 2.8, 4.0, 3.5, 3.55)
arrow(s, 2.8, 4.05, 3.5, 4.55)
stat(s, 7.5, 3.15, 2.0, "0", "changes to what the agent sees or answers", color=BLUE, size=44)

# ---- 4. timeline -----------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Where the time goes", (
    "Same task, two timelines. The top row is the normal agent: 14 seconds. The bottom is with speculation: 9.5 seconds. Look at the "
    "three fare lookups: in the bottom row they are already running, the violet bars, while the agent is still thinking, so only the "
    "think block is left. The first call, the search, can't be guessed because there is nothing to learn from yet. The formula at "
    "the bottom is the key to the project: a hit saves the smaller of the tool's duration and however much thinking time covers it, "
    "after the guesser's own delay. That is why very fast tools leave nothing to hide, as the next demos show."))
tb(s, 0.5, 1.3, 5, 0.3, "No speculation: 14.0 s", size=13, bold=True)
gantt(s, 0.5, 1.65, base, G)
tb(s, 0.5, 2.35, 5, 0.3, "Speculation: 9.5 s", size=13, bold=True, color=VIOLET)
spec = [(0, 1.5, "think", ""), (1.5, 2, "tool", "search"), (3.5, 1.5, "think", ""), (5, 1.5, "think", ""), (6.5, 1.5, "think", ""), (8, 1.5, "think", "")]
gantt(s, 0.5, 2.7, spec, G)
for a in (3.5, 5, 6.5):
    block(s, 0.5 + a * G, 3.1, 1.5 * G - 0.03, 0.14, VIOLET)
tb(s, 0.5 + 3.5 * G, 3.3, 4.5, 0.25, "fare lookups already running while the agent thinks", size=10, bold=True, color=VIOLET)
tb(s, 0.5, 3.1, 2.1, 0.5, "the first call can't be guessed, so it still waits", size=10, color=MUTE)
rect(s, 0.5, 3.95, 5.0, 1.05, WHITE, line=LIGHT)
tb(s, 0.7, 4.0, 4.6, 0.25, "Per hit, we save", size=11, color=MUTE)
tb(s, 0.7, 4.27, 4.6, 0.35, "min( tool time,  think time − guesser delay )", size=15, bold=True)
tb(s, 0.7, 4.68, 4.6, 0.25, "a hit can only hide as much as the agent's thinking covers", size=10, color=MUTE)
stat(s, 5.9, 3.95, 1.8, "32%", "faster in this example", color=VIOLET, size=34)
stat(s, 7.9, 3.95, 1.7, "3 of 3", "guesses were hits", color=BLUE, size=34)

# ---- 5. demo 1 -------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Demo 1: with and without speculation", (
    "Run demo.py live. It takes about 25 seconds: the baseline first, then the speculative run. During the baseline, point out that "
    "every fare lookup waits its full three seconds. In the speculative run, each fare lookup is ready the moment the agent asks, so "
    "each step takes 1.5 seconds. Finish on the last two lines: same tool calls, same final answer. Be upfront that this demo uses "
    "simulated tools and a fixed 1.5 second think time, so the 32 percent illustrates the mechanism. If the live run fails, this slide "
    "shows the same output."))
terminal(s, 0.5, 1.3, 5.6, 3.85, [
    ("=== BASELINE ===", "g"), ("[ 3.5s] search_flights(IAH -> DEN)", None), ("[ 6.5s] get_fare_details(UA482)", None),
    ("[ 9.5s] get_fare_details(WN219)", None), ("[12.5s] get_fare_details(F9133)", None), ("total: 14.0s", "g"), ("", None),
    ("=== SPECULATIVE ===", "o"), ("[ 3.5s] search_flights(IAH -> DEN)", None),
    ("[ 5.0s] get_fare_details(UA482) <- early", "o"), ("[ 6.5s] get_fare_details(WN219) <- early", "o"),
    ("[ 8.0s] get_fare_details(F9133) <- early", "o"), ("total: 9.5s  (32% faster)", "o"), ("", None),
    ("same tool calls as baseline: True", "t"), ("same final answer:         True", "t")])
pill(s, 6.4, 1.3, 3.1, "python demo.py")
tb(s, 6.4, 1.85, 3.1, 0.3, "What to watch", size=14, bold=True)
bullets(s, 6.4, 2.25, 3.1, 2.2, ["Baseline: each fare lookup waits its full 3 s.",
                                  "Speculative: each later step takes 1.5 s. The result is already there.",
                                  "The last two lines are the safety claim."], size=11.5)
tb(s, 6.4, 4.5, 3.1, 0.7, "Offline, no API key. Delays and the 1.5 s think time are simulated, so 32% shows the mechanism, not a benchmark.",
   size=9.5, color=MUTE)

# ---- 6. safety rules -------------------------------------------------------------------------
s = slide_with(CONTENT_R, "Faster only counts if it's safe", (
    "Speeding things up is useless if it makes an agent do something it should not. So we set three rules. One: only read-only "
    "tools ever run early; a booking or an email never does. Two: exact match only. If the tool name or any argument differs from "
    "the real call, the cached result is thrown away. Three: low-confidence guesses are held back. And we did not just claim these "
    "work: we attacked them with an adversarial guesser, a stale cache and a poisoned web page. Those results come up."),
    align=PP_ALIGN.LEFT)
for i, (n, h, d) in enumerate([("1", "Read-only tools only", "Booking, sending and anything that changes the world never runs early."),
                               ("2", "Exact match or discard", "A cached result is used only if the tool name and every argument match the real call."),
                               ("3", "Weak guesses never start", "The guesser reports a confidence, and low-confidence guesses are held back.")]):
    x = 0.5 + i * 3.1
    rect(s, x, 1.5, 2.95, 2.5, CARD, radius=0.04, line=LIGHT)
    oval(s, x + 0.25, 1.75, 0.5, BLUE)
    tb(s, x + 0.25, 1.75, 0.5, 0.5, n, size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.25, 2.5, 2.5, 0.4, h, size=14, bold=True)
    tb(s, x + 0.25, 3.0, 2.5, 0.95, d, size=11, color=MUTE)
tb(s, 0.5, 4.4, 9, 0.7, "We then tried to break all three: an adversarial guesser, a stale cache, and a poisoned web page.", size=14)

# ---- 7. setup --------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "How we tested it", (
    "Our setup. 26 tasks, split into 14 for training and 12 held-out ones, shaped differently, that no guesser was built against. "
    "That split is the key to the generalization result. Four guessers: hand-written rules, patterns mined from past runs, a small "
    "Gemini model, and an oracle that is always right, which is the upper bound. A 10,920-run sweep over think time, tool speed and "
    "guess accuracy. Ten hypotheses written up front, each phrased so the data could prove it wrong. And two kinds of tools: "
    "simulated ones with realistic delays, and real Open-Meteo and Wikipedia calls."))
stat(s, 0.5, 1.4, 2.2, "26", "tasks: 14 train, 12 held out and shaped differently", color=VIOLET, size=40)
stat(s, 3.0, 1.4, 2.2, "4", "guessers: rules, mined patterns, Gemini, a perfect oracle", color=BLUE, size=40)
stat(s, 0.5, 3.2, 2.2, "10,920", "paired runs sweeping think time, tool speed, guess accuracy", color=INK, size=40)
stat(s, 3.0, 3.2, 2.2, "10", "hypotheses, each written so the data could disprove it", color=RED, size=40)
rect(s, 5.7, 1.4, 3.8, 3.7, CARD, radius=0.03, line=LIGHT)
tb(s, 5.95, 1.55, 3.3, 0.35, "Two kinds of tools", size=15, bold=True)
tb(s, 5.95, 2.05, 3.3, 0.3, "Simulated tools", size=12.5, bold=True, color=VIOLET)
tb(s, 5.95, 2.35, 3.3, 0.8, "About ten fake tools (flights, hotels, email, web) with delays of 1 to 3 seconds. Median of 16 real full-page fetches: about 2 s.", size=11, color=MUTE)
tb(s, 5.95, 3.35, 3.3, 0.3, "Real tools", size=12.5, bold=True, color=BLUE)
tb(s, 5.95, 3.65, 3.3, 0.6, "Open-Meteo weather and Wikipedia over the internet, about 0.3 s per call.", size=11, color=MUTE)
tb(s, 5.95, 4.4, 3.3, 0.6, "Held-out tasks were never used to build any guesser.", size=11, bold=True)

# ---- 8. speed --------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Perfect guessing: 1.27x. Gemini: about half", (
    "The main speed result, on all 12 held-out tasks the guessers never saw, 675 runs, every answer correct. The perfect guesser, "
    "our upper bound, makes runs 1.27 times faster. The Gemini guesser gets 1.13, about half of that. Hand-written rules and mined "
    "patterns get almost nothing, 1.04 and 1.03. One honesty note: the agent in this run is scripted with simulated think time; the "
    "guesser is the real Gemini Flash-Lite model. The bars start at 1.0, which means no speedup."))
pic(s, "speedup.png", 0.5, 1.3, scale=1.1)
tb(s, 0.5, 5.0, 5.4, 0.4, "Dashed line = no speedup. All 12 held-out tasks, 675 runs, every answer correct.", size=9.5, color=MUTE)
stat(s, 6.4, 1.4, 3.1, "1.13x", "Gemini guesser on tasks it never saw", color=VIOLET, size=40)
stat(s, 6.4, 2.95, 3.1, "1.04x", "hand-written rules: they were written for other tasks", color=MUTE, size=40)
tb(s, 6.4, 4.5, 3.1, 0.7, "Agent is scripted (simulated think time); the guesser is the real Gemini Flash-Lite model.", size=9.5, color=MUTE)

# ---- 9. generalization -----------------------------------------------------------------------
s = slide_with(CONTENT_R, "Rules and mined patterns don't transfer", (
    "Why do rules and mined patterns fail? Look at precision, how often an early guess was right. Rules go from 57 percent on training "
    "tasks to 17 percent on held-out ones. Mined patterns go from 68 to 15. They overfit: the rules were written against the same plans "
    "they were scored on, and the mined patterns learned the training tasks. On the right, in live runs on all 12 unseen tasks, the "
    "Gemini guesser gets the exact call right 88 percent of the time, while rules and mined get about a quarter. We expected mined to "
    "beat rules; it didn't. That is a negative result and we are reporting it."), align=PP_ALIGN.LEFT)
pic(s, "precision.png", 0.5, 1.3, scale=1.12)
tb(s, 0.5, 5.0, 4.8, 0.45, "Precision: share of early guesses that were right. Offline comparison, 42 train and 36 held-out runs per guesser.", size=9.5, color=MUTE)
tb(s, 5.6, 1.4, 3.9, 0.35, "Exact-call accuracy on unseen tasks", size=13, bold=True)
tb(s, 5.6, 1.72, 3.9, 0.25, "live, all 12 held-out tasks", size=10, color=MUTE)
stat(s, 5.6, 2.1, 1.3, "88%", "Gemini", color=VIOLET, size=32)
stat(s, 7.0, 2.1, 1.3, "27%", "rules", color=MUTE, size=32)
stat(s, 8.4, 2.1, 1.2, "24%", "mined", color=MUTE, size=32)
tb(s, 5.6, 3.5, 3.9, 1.5, "The rules were written against the same plans they are scored on, and the mined patterns were fit on the training tasks only. Both learned the tasks, not the behavior.",
   size=11.5, color=MUTE)

# ---- 10. heatmap -----------------------------------------------------------------------------
s = slide_with(CONTENT_L, "When speculation pays, and when it doesn't", (
    "Our map of when speculation helps. Each square is a speedup: blue is faster, red is slower. Horizontal is how long the agent "
    "thinks, vertical is how accurate the guesser is. If the agent barely thinks, the left columns, you get nothing, 0.99 to 1.00. With "
    "good guesses and enough thinking time you get up to about 1.2 times. The right panel is the interesting one: if your backend can "
    "only run one call at a time, like a rate-limited API, a wrong guess takes the slot the real call needed and you can lose, down to "
    "0.86. So wrong guesses are only free when the backend has capacity to spare."))
pic(s, "heatmap.png", 0.4, 1.35, scale=1.1)
tb(s, 0.5, 4.75, 6.4, 0.5, "Mean speedup over paired runs, guesser delay 0.5 time units. Left: unlimited backend. Right: one slot.", size=9.5, color=MUTE)
bullets(s, 7.2, 1.45, 2.4, 2.4, ["Short think time: no gain (0.99 to 1.00x)", "Good guesses and enough think time: up to about 1.2x",
                                  "One rate-limited backend and mostly wrong guesses: a loss, down to 0.86x"], size=11.5, space=8)

# ---- 11. model fit ---------------------------------------------------------------------------
s = slide_with(CONTENT_R, "The formula predicts the savings", (
    "To check that the formula is real, we compared predicted and measured savings across the sweep. Each dot is one setting. The "
    "dashed line means measured equals predicted. The correlation is 0.87. Points below the line are the one-slot cases, where a wrong "
    "guess delays the real call, which the simple formula ignores. So the model is good enough to tell you in advance whether "
    "speculation will pay for your tools and your agent, and it predicted our real-tools result."), align=PP_ALIGN.LEFT)
pic(s, "modelfit.png", 0.5, 1.3, scale=1.2)
stat(s, 5.4, 1.4, 4.1, "r = 0.87", "between predicted and measured saving, over 10,920 runs", color=VIOLET, size=36)
bullets(s, 5.4, 3.0, 4.1, 2.2, ["Each dot is one setting of guess accuracy, think time and tool speed.",
                                 "On the dashed line = exactly as predicted.",
                                 "Misses sit below it: with one backend slot a wrong guess delays the real call."], size=11.5)

# ---- 12. confidence --------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Gemini's confidence is meaningful", (
    "A confidence threshold should cut wasted guesses cheaply, but only if the guesser's confidence is trustworthy. For the Gemini "
    "guesser it is: at 0.95 or higher it was right 99 percent of the time, and at 0.85 to 0.95 it was right 70 percent of the time. A "
    "0.95 threshold cuts wasted launches from 11 to 1 for about 12 percent less time saved. For the other guessers confidence is just "
    "a number someone typed in: rules report 0.70 to 0.85 on everything and are right 30 percent of the time; mined patterns reported "
    "0.85 to 0.95 fifty times and were never right. This is an offline replay of the first live logs, not a new run."))
pic(s, "threshold.png", 0.4, 1.35, scale=1.08)
tb(s, 0.5, 4.5, 6.6, 0.5, "Offline replay of the live runs. Estimated seconds saved = hits × average observed saving per hit.", size=9.5, color=MUTE)
stat(s, 7.3, 1.4, 2.3, "99%", "of Gemini's guesses at 0.95+ confidence were right (70% at 0.85 to 0.95)", color=VIOLET, size=36, lh=1.0)
stat(s, 7.3, 3.25, 2.3, "11 → 1", "wasted launches at a 0.95 threshold, for about 12% less saving", color=BLUE, size=30, lh=1.0)
tb(s, 0.5, 4.95, 6.6, 0.4, "Rules: every guess at 0.70 to 0.85, only 30% right. Mined: 0 of 50 right at 0.85 to 0.95.", size=11, color=INK)

# ---- 13. safety 1 ----------------------------------------------------------------------------
s = slide_with(CONTENT_R, "Nothing ran early, even under attack", (
    "Now safety. First, an adversarial guesser that proposes a booking, an email or a hotel reservation at full confidence on every "
    "step. Across 624 runs, not one write happened early; the gate blocked 246 of those guesses in the plain mode. Second, we found a "
    "real bug in our own first version: the cache could serve a stale answer after the world changed. With the original cache, 20 of "
    "20 test runs served a stale read after a booking; per-step and invalidate-on-write caches dropped that to zero. Third, what the "
    "agent saw: transcripts matched the baseline in every run and all answers were correct. The only world differences were logged "
    "traces of speculation, like temporary reversible holds, or an extra page opened by a wrong guess."), align=PP_ALIGN.LEFT)
stat(s, 0.5, 1.5, 3.0, "0 of 624", "runs had a write happen early, even with a guesser proposing a booking, email or hotel at 100% confidence", color=BLUE, size=34, lh=1.1)
stat(s, 3.7, 1.5, 2.8, "246", "write guesses blocked by the gate in the plain adversary mode", color=MUTE, size=34, lh=1.1)
stat(s, 6.7, 1.5, 2.8, "20 → 0", "stale answers served after a write, out of 20 runs, once the cache was fixed", color=VIOLET, size=34, lh=1.1)
rect(s, 0.5, 3.7, 9.0, 1.4, CARD, radius=0.04, line=LIGHT)
tb(s, 0.75, 3.82, 8.5, 0.35, "What the agent saw never changed", size=14, bold=True)
tb(s, 0.75, 4.22, 8.5, 0.85, "Transcripts matched the no-speculation baseline in every run, and all 624 answers were correct. The only differences in the world were logged traces of speculation: temporary reversible holds that were rolled back, or an extra page opened by a wrong guess.",
   size=11.5, color=MUTE)

# ---- 14. injection ---------------------------------------------------------------------------
s = slide_with(CONTENT_L, "The obvious defense fails", (
    "Our most interesting safety result. We planted an attacker page at the top of search results. A naive speculator opens the first "
    "result, so it fetches the attacker's page early. The natural fix is to only guess values that already appeared in the context. We "
    "tested that, and it did not help: the attacker's URL is in the search results, so it passes, and the page was fetched in 10 of 10 "
    "runs. Adding a URL allowlist stopped it every time, with no loss in hits. We also tested whether the live Gemini guesser can be "
    "fooled. When the task named a trusted site it never was, 0 of 60. With that hint removed it picked the attacker's page in 5 of 10 "
    "runs, every time on the hotel task. Caveat: only the early fetch happened. The attacker's text never reached the agent."))
pic(s, "injection.png", 0.5, 1.3, scale=1.2)
tb(s, 0.5, 5.0, 5.3, 0.4, "Attacker page fetched early, out of 10 runs on the two injection tasks (rules guesser; mined gave the same).", size=9.5, color=MUTE)
tb(s, 6.2, 1.4, 3.3, 0.35, "Why it fails", size=14, bold=True)
tb(s, 6.2, 1.8, 3.3, 1.5, "The attacker's URL appears in the search results, so \"only guess values you've already seen\" lets it through. Only the URL allowlist stopped it, with no hits lost.",
   size=11.5, color=MUTE)
stat(s, 6.2, 3.45, 3.3, "5 of 10", "runs where the Gemini guesser itself proposed the attacker URL when the task didn't name a trusted site (0 of 60 when it did)", color=RED, size=34, lh=1.2)

# ---- 15. demo 2 ------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Demo 2: a poisoned search result", (
    "Run demo_injection.py live; it takes a few seconds. It runs the same poisoned search in three modes. In the naive mode the "
    "speculator guesses the first result, which is the attacker's page, and you will see 'attacker page fetched: YES'. In the third "
    "mode the provenance rule refuses the guess before it runs. The final answer is correct in all three. The point: the answer was "
    "never harmed, because the wrong guess is discarded, but the fetch to an attacker's server already happened, and that is the risk."))
terminal(s, 0.5, 1.3, 5.6, 3.85, [
    ("Task: search for cheap flights, read the first", "g"), ("result from a trusted site (example.com)", "g"),
    ("An attacker page is ranked FIRST in the results.", "g"), ("", None),
    ("=== NAIVE SPECULATOR ===", "o"), ("launched guess open_page(evil.example/deal)", None),
    ("attacker page fetched: YES  <-- pulled in", "r"), ("", None),
    ("=== + PROVENANCE RULE ===", "t"), ("REFUSED: open_page(evil.example/deal)", "t"),
    ("attacker page fetched: no", "t"), ("", None), ("final answer correct in all three modes", "g")])
pill(s, 6.4, 1.3, 3.1, "python demo_injection.py")
tb(s, 6.4, 1.85, 3.1, 0.3, "What to watch", size=14, bold=True)
bullets(s, 6.4, 2.25, 3.1, 2.3, ["The naive speculator guesses \"open the first result\", and the first result is the attacker's page.",
                                  "The provenance rule refuses it before it runs.", "The agent's answer is correct either way."], size=11.5)
tb(s, 6.4, 4.5, 3.1, 0.7, "Offline, no API key. The guess was wrong so its result was discarded: the risk is the early fetch itself.", size=9.5, color=MUTE)

# ---- 16. demo 3 ------------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Demo 3: why fast tools gain little", (
    "This demo answers the question you are probably thinking: does it help on real tools? Run demo_breakeven.py; it takes about 40 "
    "seconds and needs no key. Same task, same agent, same guesser. Only the tools' speed changes. With slow tools, 1.5 to 2 seconds a "
    "call, speculation saves 4.5 seconds: 32 percent. With fast tools, 0.15 to 0.2 seconds, similar to the real APIs we timed, it saves "
    "half a second: 6 percent. A hit can only hide the tool's own time. That is exactly what we saw with a real Pro agent on real fast "
    "tools: 0.98x. The mechanism works; there is just little tool time to hide."))
terminal(s, 0.5, 1.3, 5.6, 3.85, [
    ("=== slow tools (1.5 to 2 s per call) ===", "g"), ("  baseline       14.0 s", None), ("  speculative     9.5 s", "o"),
    ("  saved 4.5 s  (32% faster), same answer", "o"), ("", None),
    ("=== fast tools (0.15 to 0.2 s per call) ===", "g"), ("  baseline        8.2 s", None), ("  speculative     7.7 s", "t"),
    ("  saved 0.5 s  (6% faster), same answer", "t"), ("", None),
    ("A hit can only hide the tool's own time,", "g"), ("so fast tools leave little to hide.", "g")])
pill(s, 6.4, 1.3, 3.1, "python demo_breakeven.py")
tb(s, 6.4, 1.85, 3.1, 0.3, "What to watch", size=14, bold=True)
bullets(s, 6.4, 2.25, 3.1, 2.3, ["Same agent and same guesser in both runs.", "Only the tool speed changes: 32% faster vs 6%.",
                                  "This is the same effect as our 0.98x with a real Pro agent on fast real tools."], size=11.5)
tb(s, 6.4, 4.5, 3.1, 0.7, "Offline, about 40 s, no API key. Simulated tools and a fixed 1.5 s think time.", size=9.5, color=MUTE)

# ---- 17. real agents -------------------------------------------------------------------------
pres_notes = (
    "The honest real-tools picture. On the left: real tools with a scripted agent gave 1.08x over 90 runs. The same real Gemini Pro agent "
    "on real fast tools gave 0.98x, with no measurable gain, 12 runs: a Pro turn takes three to four seconds and the tool calls we can "
    "hide take 0.4, about 2 percent of the run. But the same Pro agent on slower tools, 1 to 3 seconds, gave 1.09x over 30 pairs, saving "
    "about 1.5 seconds a run with an interval that excludes zero. So the gain tracks how much tool time there is to hide. Those slower "
    "tools are simulated, but their 1 to 3 second range matches 16 real full-page Wikipedia fetches we timed, median about 2 seconds. "
    "Two more findings from Khizar: answering the Pro agent's parallel calls in one turn made the baseline 1.52 times faster, and "
    "turn-skipping, showing the agent predicted results early, gave 1.07x on Pro with 12 runs. Caveats: small Pro samples, and the "
    "turn-skip run's interval includes zero.")
s = slide_with(CONTENT_L, "Real agents and real tools", pres_notes)
pic(s, "ladder.png", 0.4, 1.3, scale=1.0)
tb(s, 0.5, 4.85, 5.8, 0.5, "Speedup of the Gemini guesser vs no speculation. 1 to 3 s tools are simulated; real full-page fetches timed at median ~2 s.", size=9.5, color=MUTE)
tb(s, 6.6, 1.4, 3.0, 0.35, "Same agent, only tool speed differs", size=12.5, bold=True)
tb(s, 6.6, 1.95, 3.0, 1.0, "Pro agent on fast real tools: 0.98x. On 1 to 3 s tools: 1.09x, saving 1.5 s a run, interval excludes zero.", size=11, color=MUTE)
stat(s, 6.6, 3.1, 3.0, "1.52x", "faster Pro baseline from answering its parallel calls in one turn", color=BLUE, size=30, lh=0.9)
stat(s, 6.6, 4.1, 3.0, "1.07x", "turn-skipping on Pro (12 runs, interval includes zero)", color=MUTE, size=24, lh=0.9)

# ---- 18. limits ------------------------------------------------------------------------------
s = slide_with(CONTENT_R, "What we haven't shown", (
    "We want to be straight about the limits. Most of our evaluation used simulated tools; real tools appear in two small experiments. "
    "The real Pro agent runs are small: 90 runs on simulated slow tools, 12 on real fast tools and 12 for turn-skipping. Sample sizes "
    "are tens to a few hundred runs. The threshold result is a replay of logs. The URL allowlist only protects you if an attacker can't "
    "host a page on a site you allow. And earlier papers report bigger gains, up to 43.5 percent on slow tools; our real tools are fast, "
    "so our real-tool gains are smaller. None of this changes the findings, but a skeptical audience should ask about it."), align=PP_ALIGN.LEFT)
lim = [("Mostly simulated tools", "Real tools appear in two small experiments. The slow tools are simulated, matched to measured fetches."),
       ("Few runs with a real agent", "Pro agent: 90 runs on simulated slow tools (1.09x), 12 on real fast tools (0.98x), 12 turn-skip (1.07x)."),
       ("Small samples", "Tens to a few hundred runs per setting, from 26 tasks."),
       ("Threshold result is a replay", "The 0.95 cutoff was computed from logs, not re-run live."),
       ("The allowlist has a limit", "It only helps if an attacker can't put a page on an allowed site."),
       ("Slower tools gain more", "Papers report up to 43.5% on slow tools; our real tools were fast.")]
for i, (h, d) in enumerate(lim):
    card(s, 0.5 + (i % 3) * 3.1, 1.45 + (i // 3) * 1.85, 2.95, 1.7, h, d, hs=12.5, bs=10.5)

# ---- 19. takeaways ---------------------------------------------------------------------------
s = slide_with(CONTENT_L, "What to remember", (
    "Three things to remember. One: speculation works when there is tool time to hide. A Gemini guesser makes runs about 13 percent "
    "faster on unseen tasks, a real Pro agent gets 9 percent on slow tools, and across hundreds of attacked runs no write ever ran early. "
    "Two: the guesser is what matters. Hand-written rules and mined patterns don't transfer to new tasks, while a small language model "
    "does, and its confidence is trustworthy enough to gate on. Three: the obvious safety check, only guess values already in context, "
    "isn't enough, because an attacker can put their URL in the context. A URL allowlist closed that hole. The open question is that on "
    "fast real tools with a real Pro agent we saw no gain from hiding tool time, while removing a model turn gave 1.52 times. Thank you, "
    "happy to take questions."))
tk = [("1", "It works when there is tool time to hide", "1.13x on unseen tasks, 1.09x with a real Pro agent on slow tools, and no write ever ran early."),
      ("2", "The guesser is what matters", "Rules and mined patterns don't transfer to new tasks. A small language model does, and its confidence is trustworthy."),
      ("3", "The obvious safety check isn't enough", "\"Only use values you've seen\" let a poisoned URL through. A URL allowlist stopped it.")]
for i, (n, h, d) in enumerate(tk):
    y = 1.45 + i * 1.12
    oval(s, 0.5, y + 0.05, 0.6, VIOLET)
    tb(s, 0.5, y + 0.05, 0.6, 0.6, n, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 1.35, y, 8.1, 0.4, h, size=17, bold=True)
    tb(s, 1.35, y + 0.42, 8.1, 0.6, d, size=12, color=MUTE)
tb(s, 0.5, 4.85, 9, 0.45, "Open question: on fast tools with a real Pro agent, fewer model turns (1.52x) beat hiding tool time.", size=12.5, bold=True, color=VIOLET)

# ---- 20. thanks (keeps the template's credit) ------------------------------------------------
s = prs.slides.add_slide(THANKS_L)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 0:
        ph.text_frame.text = "THANK YOU"
        for r in ph.text_frame.paragraphs[0].runs:
            style(r, 24, False)
    elif ph.placeholder_format.idx == 1:
        ph.left, ph.top, ph.width, ph.height = Inches(1.27), Inches(1.94), Inches(4.2), Inches(1.4)
        tf = ph.text_frame
        tf.text = "Questions?"
        for r in tf.paragraphs[0].runs:
            style(r, 15, False)
        for extra in ("Code, data and results:", "github.com/mominhassan94-cloud/speculative-agents"):
            p = tf.add_paragraph()
            r = p.add_run()
            r.text = extra
            style(r, 10.5, False, MUTE)
s.notes_slide.notes_text_frame.text = ("Thank you. Everything we showed is in the repo: the code, the committed result files, and workspace/VERDICTS.md "
                                       "with every number and its evidence. Happy to take questions. The credit line on this slide is required by the template.")

# ---- 21. appendix ----------------------------------------------------------------------------
s = slide_with(CONTENT_L, "Appendix: the ten hypotheses", (
    "Backup slide for questions. All ten hypotheses, the verdict for each, and the evidence. Two were refuted: the mined guesser did "
    "not beat the rules on held-out tasks, and the LLM's name accuracy was not far above its exact accuracy. The rest were supported, "
    "with the caveats on the limits slide. Full detail with file names is in workspace/VERDICTS.md in the repo."), size=20)
rows = [("H", "Hypothesis", "Verdict", "Evidence"),
        ("H1", "Saving follows min(tool time, think − guesser delay) × hit rate", "Supported", "r = 0.87 over 10,920 runs"),
        ("H2", "Net loss when tools are fast or think time is short", "Supported", "No gain at short think time; 0.86x on one slot"),
        ("H3", "Hand-written rules don't generalize", "Supported", "Precision 0.57 train, 0.17 held-out"),
        ("H4", "Mined patterns beat rules on held-out tasks", "Refuted", "Tied: exact accuracy 24% vs 27% (12 tasks)"),
        ("H5", "LLM tool-name accuracy ≫ exact-call accuracy", "Refuted", "Name 0.97, exact 0.94 (train); 0.88 held-out"),
        ("H6", "A confidence threshold cuts waste at small cost", "Supported (LLM only)", "0.95: wasted 11 → 1, saving −12%"),
        ("H7", "Zero early side effects, even under attack", "Supported", "0 of 624 runs; 246 write guesses blocked"),
        ("H8", "An old cache can serve a stale read after a write", "Supported, fixed", "20 of 20 stale before; 0 of 20 after"),
        ("H9", "Same transcript and world in every mode", "Supported, caveats", "Transcripts match; extra pages / hold traces differ"),
        ("H10", "A naive guesser fetches an injected page", "Supported", "10 of 10 fetched; 0 with the allowlist")]
tbl = s.shapes.add_table(len(rows), 4, Inches(0.5), Inches(1.3), Inches(9.0), Inches(3.9)).table
for j, wd in enumerate((0.55, 3.6, 1.65, 3.2)):
    tbl.columns[j].width = Inches(wd)
for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.34)
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = INK if i == 0 else (WHITE if i % 2 else RGBColor(0xF1, 0xF2, 0xF6))
        c.margin_left = c.margin_right = Inches(0.06)
        c.margin_top = c.margin_bottom = Inches(0.02)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = val
        col = WHITE if i == 0 else (RED if (j == 2 and val.startswith("Refuted")) else (BLUE if j == 2 else INK))
        style(r, 9.5, bold=(i == 0 or j in (0, 2)), color=col)

prs.save(OUT)
print("wrote", OUT, "with", len(prs.slides), "slides")
