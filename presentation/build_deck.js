// Builds presentation/Speculative-Agents.pptx  (pptxgenjs).
//   NODE_PATH=<folder with node_modules/pptxgenjs> node presentation/build_deck.js
// Every number on the slides comes from workspace/VERDICTS.md and the CSVs in workspace/results/.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL_DIR;                 // folder holding scripts/apply_theme.js
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));

const CHARTS = path.join(__dirname, "charts");
const OUT = path.join(__dirname, "Speculative-Agents.pptx");
const SIZES = JSON.parse(fs.readFileSync(path.join(CHARTS, "sizes.json"), "utf8"));

const THEME = {
  name: "Speculation",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "13202F", lt1: "FFFFFF", dk2: "4A5868", lt2: "EEF1F5",
    accent1: "FF6B35",   // signal orange: speculation, hits, speed
    accent2: "1F7A8C",   // teal: safe, blocked
    accent3: "9AA5B1",   // grey-blue: waiting, baseline
    accent4: "C0392B",   // red: danger
    accent5: "E9B44C",   // gold
    accent6: "5B6C8F",   // slate
    hlink: "1F7A8C", folHlink: "5B6C8F",
  },
};
// hex copies, for the options pptxgenjs only takes as hex (chart colours, backgrounds)
const HEX = { ink: "13202F", white: "FFFFFF", mute: "4A5868", panel: "EEF1F5", orange: "FF6B35", teal: "1F7A8C",
  grey: "9AA5B1", red: "C0392B", gold: "E9B44C", slate: "5B6C8F", grid: "DDE2E8", term: "0C1722" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                               // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Guess the next tool call, start it early";
pres.author = "Momin Hassan and Khizar Juma";
pres.subject = "Speculative tool execution for LLM agents (CSE 289)";
const C = pres.SchemeColor;

// ---- layouts ------------------------------------------------------------------------------
const TITLE_BOX = { x: 0.6, y: 0.4, w: 12.1, h: 1.15, fontSize: 30, bold: true, align: "left", valign: "top", margin: 0 };
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.white },
  objects: [{ placeholder: { options: { name: "title", type: "title", ...TITLE_BOX, color: C.text1 }, text: "" } }],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 11, color: "8A94A0", align: "right" },
});
pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.ink },
  objects: [{ placeholder: { options: { name: "title", type: "title", ...TITLE_BOX, color: C.background1 }, text: "" } }],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 11, color: "8A94A0", align: "right" },
});
pres.defineSlideMaster({
  title: "TITLE", background: { color: HEX.ink },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.45, w: 11.4, h: 1.7, fontSize: 48, bold: true,
        align: "left", valign: "bottom", margin: 0, color: C.background1 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.8, y: 3.3, w: 11.4, h: 0.6, fontSize: 24,
        align: "left", valign: "top", margin: 0, color: C.accent3 }, text: "" } },
  ],
});

// ---- helpers ------------------------------------------------------------------------------
function text(slide, str, o) { slide.addText(str, { isTextBox: true, margin: 0, fontFace: "Calibri", color: C.text1, ...o }); }
function box(slide, x, y, w, h, fill, o = {}) {
  slide.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0 }, rectRadius: 0.08, ...o });
}
function arrow(slide, x1, y1, x2, y2, color = C.text2) {
  slide.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipV: y2 < y1, flipH: x2 < x1, line: { color, width: 2, endArrowType: "triangle" } });
}
function stat(slide, x, y, w, big, label, color, bigSize = 54) {
  text(slide, big, { x, y, w, h: bigSize / 72 * 1.15, fontSize: bigSize, bold: true, fontFace: "Cambria", color, valign: "top" });
  text(slide, label, { x, y: y + bigSize / 72 * 1.2, w, h: 1.0, fontSize: 15, color: C.text2, valign: "top" });
}
function pill(slide, x, y, w, str) {          // a command, drawn like a terminal chip
  box(slide, x, y, w, 0.5, HEX.term);
  text(slide, str, { x: x + 0.2, y, w: w - 0.4, h: 0.5, fontFace: "Courier New", fontSize: 16, color: C.background1, valign: "middle", bold: true });
}
function terminal(slide, x, y, w, h, lines) {   // lines: [text, colourKey?]
  box(slide, x, y, w, h, HEX.term);
  const col = { o: C.accent1, t: C.accent2, r: C.accent4, g: C.accent3, d: C.accent3 };
  const runs = lines.map(([s, k], i) => ({ text: s === "" ? " " : s,
    options: { color: k ? col[k] : C.background1, breakLine: i < lines.length - 1, bold: k === "o" || k === "r" || k === "t" } }));
  slide.addText(runs, { x: x + 0.3, y: y + 0.2, w: w - 0.6, h: h - 0.4, fontFace: "Courier New", fontSize: 14,
    valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 2 });
}
function bullets(slide, items, o) {
  const runs = items.map((s, i) => ({ text: s, options: { bullet: { indent: 18 }, breakLine: i < items.length - 1, paraSpaceAfter: 9 } }));
  slide.addText(runs, { isTextBox: true, margin: 0, fontFace: "Calibri", fontSize: 17, color: C.text1, valign: "top", ...o });
}
function pic(slide, name, x, y, dim, alt) {      // place a chart PNG, keeping its aspect ratio
  const [pw, ph] = SIZES[name];
  const w = dim.w || dim.h * pw / ph, h = dim.h || dim.w * ph / pw;
  slide.addImage({ path: path.join(CHARTS, name), x, y, w, h, altText: alt });
}
function caption(slide, str, o) { text(slide, str, { fontSize: 12, color: C.text2, valign: "top", ...o }); }
function title(slide, str) { slide.addText(str, { placeholder: "title" }); }

// ---- 1. title -----------------------------------------------------------------------------
pres.addSection({ title: "Intro" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Intro" });
s.addText("Guess the next tool call, start it early", { placeholder: "title" });
s.addText("Speculative tool execution for LLM agents", { placeholder: "sub" });
text(s, "CSE 289 · AI for Engineers · Team The Mockingducks", { x: 0.8, y: 4.35, w: 11, h: 0.4, fontSize: 18, color: C.background1 });
text(s, "Momin Hassan and Khizar Juma", { x: 0.8, y: 4.8, w: 11, h: 0.4, fontSize: 18, color: C.accent3 });
// motif: the same "think / wait" blocks that the whole talk is about, without and with speculation
const mx = 0.8, mw = 0.62;                                  // 0.62 in per second, 14 s -> 8.7 in
[[0, 1.5, "g"], [1.5, 2, "s"], [3.5, 1.5, "g"], [5, 1.5, "s"], [6.5, 1.5, "g"], [8, 1.5, "s"], [9.5, 1.5, "g"], [11, 1.5, "s"], [12.5, 1.5, "g"]]
  .forEach(([a, d, k]) => s.addShape(pres.ShapeType.rect, { x: mx + a * mw, y: 5.75, w: d * mw - 0.04, h: 0.3,
    fill: { color: k === "g" ? C.accent3 : C.accent6 }, line: { color: HEX.ink, width: 0 } }));
[[0, 1.5, "g"], [1.5, 2, "s"], [3.5, 1.5, "o"], [5, 1.5, "o"], [6.5, 1.5, "o"], [8, 1.5, "g"]]
  .forEach(([a, d, k]) => s.addShape(pres.ShapeType.rect, { x: mx + a * mw, y: 6.25, w: d * mw - 0.04, h: 0.3,
    fill: { color: k === "g" ? C.accent3 : k === "s" ? C.accent6 : C.accent1 }, line: { color: HEX.ink, width: 0 } }));
text(s, "waiting on tools, one after another", { x: mx + 9.0, y: 5.72, w: 3.4, h: 0.35, fontSize: 13, color: C.accent3, valign: "middle" });
text(s, "same work, finished sooner", { x: mx + 5.9, y: 6.22, w: 3.4, h: 0.35, fontSize: 13, color: C.accent1, valign: "middle" });
s.addNotes("Quick intro. We are Team The Mockingducks. The project is about making AI agents faster by not letting them sit idle while a tool runs. The two rows at the bottom are the whole talk in one picture: the top row is an agent thinking, then waiting on a tool, over and over. The bottom row does the same work in less time, because we start the next tool call before the agent asks for it. Today we show that it works, how much it helps, and whether it stays safe.");

// ---- 2. the problem -----------------------------------------------------------------------
pres.addSection({ title: "How it works" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "How it works" });
title(s, "Agents spend almost half their time waiting on tools");
const GX = 0.6, GS = 0.84;                                 // gantt x origin and inches per second
function gantt(slide, y, blocks, h = 0.55) {
  blocks.forEach(([a, d, k, label]) => {
    const fill = k === "think" ? C.accent3 : k === "tool" ? C.accent6 : C.accent1;
    slide.addShape(pres.ShapeType.rect, { x: GX + a * GS, y, w: d * GS - 0.05, h, fill: { color: fill }, line: { color: HEX.white, width: 0 } });
    if (label) text(slide, label, { x: GX + a * GS, y, w: d * GS - 0.05, h, fontSize: 13, color: C.background1, align: "center", valign: "middle", bold: true });
  });
}
const base = [[0, 1.5, "think"], [1.5, 2, "tool", "search"], [3.5, 1.5, "think"], [5, 1.5, "tool", "fare"], [6.5, 1.5, "think"],
  [8, 1.5, "tool", "fare"], [9.5, 1.5, "think"], [11, 1.5, "tool", "fare"], [12.5, 1.5, "think"]];
text(s, "One task from our demo: compare nonstop flights, 4 tool calls (tool delays are simulated)", { x: 0.6, y: 1.75, w: 11, h: 0.4, fontSize: 15, color: C.text2 });
gantt(s, 2.3, base);
text(s, "0 s", { x: GX, y: 2.9, w: 0.6, h: 0.3, fontSize: 12, color: C.text2 });
text(s, "14.0 s", { x: GX + 14 * GS - 0.9, y: 2.9, w: 0.9, h: 0.3, fontSize: 12, color: C.text2, align: "right" });
// legend
s.addShape(pres.ShapeType.rect, { x: 0.6, y: 3.42, w: 0.22, h: 0.22, fill: { color: C.accent3 }, line: { color: HEX.white, width: 0 } });
text(s, "agent thinking", { x: 0.92, y: 3.38, w: 2, h: 0.3, fontSize: 14, color: C.text2, valign: "middle" });
s.addShape(pres.ShapeType.rect, { x: 2.9, y: 3.42, w: 0.22, h: 0.22, fill: { color: C.accent6 }, line: { color: HEX.white, width: 0 } });
text(s, "agent idle, waiting for a tool", { x: 3.22, y: 3.38, w: 3.6, h: 0.3, fontSize: 14, color: C.text2, valign: "middle" });
stat(s, 0.6, 4.2, 3.3, "46%", "of the run (6.5 of 14 s) is pure waiting", C.accent4, 66);
bullets(s, ["An agent loops: ask the model, run a tool, wait, ask again.",
  "While the tool runs, the agent can't do anything else.",
  "But the next step is often predictable. A search returns five links, and the agent opens the first one."],
  { x: 4.6, y: 4.25, w: 8.1, h: 2.1, fontSize: 18 });
caption(s, "Related work (PASTE, arXiv 2603.18897) reports up to 43.5% lower task time on workloads with slow tools.", { x: 0.6, y: 6.85, w: 11.5, h: 0.3 });
s.addNotes("Here is the problem. This is one real task from our demo: compare flight prices. The agent thinks, calls a tool, waits, thinks again. Add up the dark blocks and almost half of the fourteen seconds, six and a half, is the agent just waiting. Nothing is wrong with the agent. The tools simply take time. The key observation is that the next step is often predictable. After a search returns flights, the agent will almost certainly look up each flight's fare. So why wait for it to ask? Quick honesty point: the tool delays here are simulated in our demo, and we report real-tool numbers later. Earlier work, for example PASTE, reports up to 43.5 percent lower task time when tools are slow.");

// ---- 3. the idea --------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "How it works" });
title(s, "Run the likely next call early, and keep it only if it matches");
const by1 = 2.0;
box(s, 0.6, by1, 2.5, 1.0, HEX.ink);
text(s, "A tool result comes back to the agent", { x: 0.75, y: by1, w: 2.2, h: 1.0, fontSize: 16, color: C.background1, bold: true, valign: "middle" });
box(s, 3.9, by1, 2.9, 1.0, HEX.white, { line: { color: HEX.orange, width: 3 } });
text(s, "A small, fast model guesses the next call", { x: 4.05, y: by1, w: 2.6, h: 1.0, fontSize: 16, bold: true, valign: "middle" });
box(s, 7.6, by1, 2.5, 1.0, HEX.teal);
text(s, "Read-only and confident?", { x: 7.75, y: by1, w: 2.2, h: 1.0, fontSize: 16, color: C.background1, bold: true, valign: "middle", align: "center" });
box(s, 10.9, by1, 1.85, 1.0, HEX.orange);
text(s, "Start it now, cache the result", { x: 11.0, y: by1, w: 1.65, h: 1.0, fontSize: 15, color: C.background1, bold: true, valign: "middle", align: "center" });
arrow(s, 3.1, by1 + 0.5, 3.9, by1 + 0.5); arrow(s, 6.8, by1 + 0.5, 7.6, by1 + 0.5); arrow(s, 10.1, by1 + 0.5, 10.9, by1 + 0.5);
text(s, "yes", { x: 10.2, y: by1 + 0.12, w: 0.6, h: 0.3, fontSize: 13, color: C.text2, align: "center" });
text(s, "no: do nothing", { x: 7.6, y: by1 + 1.12, w: 2.5, h: 0.3, fontSize: 14, color: C.text2, align: "center" });
text(s, "This runs in the background, while the agent is still thinking.", { x: 0.6, y: 3.3, w: 8, h: 0.35, fontSize: 15, color: C.text2 });
// second row: the real call arrives
const by2 = 4.35;
box(s, 0.6, by2, 3.2, 1.0, HEX.panel);
text(s, "The agent makes its real call", { x: 0.75, y: by2, w: 2.9, h: 1.0, fontSize: 17, bold: true, valign: "middle" });
box(s, 5.3, by2 - 0.35, 4.0, 0.95, HEX.teal);
text(s, "Same tool and arguments: hand back the cached result, no waiting", { x: 5.45, y: by2 - 0.35, w: 3.7, h: 0.95, fontSize: 15, color: C.background1, bold: true, valign: "middle" });
box(s, 5.3, by2 + 0.8, 4.0, 0.95, HEX.grey);
text(s, "Anything else: throw the guess away, run the real call as normal", { x: 5.45, y: by2 + 0.8, w: 3.7, h: 0.95, fontSize: 15, color: C.text1, bold: true, valign: "middle" });
arrow(s, 3.8, by2 + 0.5, 5.3, by2 + 0.12); arrow(s, 3.8, by2 + 0.5, 5.3, by2 + 1.27);
stat(s, 9.9, by2 - 0.3, 2.9, "0", "changes to what the agent sees or answers", C.accent2, 60);
s.addNotes("This is the whole idea. After every tool result we run a small, fast model on the side. It guesses what the agent will call next. If that call is read-only and the guesser is confident, we start it right away in the background and cache the result. Later, when the agent makes its real call, there are two cases. If the tool and arguments match exactly, we hand back the cached result instantly. If not, we throw the guess away and run the real call like normal. The important design point: the agent never sees our guesses, so its reasoning and its answers are unchanged. Only the waiting shrinks.");

// ---- 4. the timeline ----------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "How it works" });
title(s, "Where the time goes, with and without speculation");
text(s, "No speculation: 14.0 s", { x: 0.6, y: 1.75, w: 6, h: 0.4, fontSize: 18, bold: true, color: C.text1 });
gantt(s, 2.25, base);
text(s, "Speculation: 9.5 s", { x: 0.6, y: 3.2, w: 6, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
const spec = [[0, 1.5, "think"], [1.5, 2, "tool", "search"], [3.5, 1.5, "think"], [5, 1.5, "think"], [6.5, 1.5, "think"], [8, 1.5, "think"]];
gantt(s, 3.7, spec);
[3.5, 5, 6.5].forEach((a) => s.addShape(pres.ShapeType.rect, { x: GX + a * GS, y: 4.3, w: 1.5 * GS - 0.05, h: 0.2, fill: { color: C.accent1 }, line: { color: HEX.white, width: 0 } }));
text(s, "fare lookups already running while the agent thinks", { x: GX + 3.5 * GS, y: 4.55, w: 5, h: 0.3, fontSize: 13, color: C.accent1, bold: true });
text(s, "the first call can't be guessed, so it still waits", { x: GX, y: 4.3, w: 2.8, h: 0.6, fontSize: 13, color: C.text2, valign: "top" });
box(s, 0.6, 5.35, 6.4, 1.3, HEX.panel);
text(s, "Per hit, we save", { x: 0.85, y: 5.45, w: 5.9, h: 0.35, fontSize: 15, color: C.text2 });
text(s, "min( tool time,  think time − guesser delay )", { x: 0.85, y: 5.8, w: 5.9, h: 0.5, fontSize: 21, bold: true, fontFace: "Cambria", color: C.text1 });
text(s, "so a hit can only hide as much as the agent's thinking covers", { x: 0.85, y: 6.28, w: 5.9, h: 0.3, fontSize: 13, color: C.text2 });
stat(s, 7.7, 5.2, 2.3, "32%", "faster in this example", C.accent1, 54);
stat(s, 10.3, 5.2, 2.5, "3 of 3", "guesses were hits", C.accent2, 54);
s.addNotes("Same task, two timelines. The top row is the normal agent: 14 seconds. The bottom row is with speculation: 9.5 seconds. Look at the three fare lookups. In the bottom row they are already running, the orange bars, while the agent is still thinking, so the grey think block is all that's left. The very first call, the search, can't be guessed because there is nothing to learn from yet, so it still waits. The formula at the bottom is the key to the whole project: a hit saves the smaller of the tool's duration and however much thinking time covers it after the guesser's own delay. That is why very fast tools or very short thinking leave nothing to hide, and we will see that in the heatmap later.");

// ---- 5. demo 1 ----------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "How it works" });
title(s, "Demo 1: same task, with and without speculation");
terminal(s, 0.6, 1.75, 7.3, 4.95, [
  ["=== BASELINE ===", "g"],
  ["[ 3.5s] search_flights(IAH -> DEN)"],
  ["[ 6.5s] get_fare_details(UA482)"],
  ["[ 9.5s] get_fare_details(WN219)"],
  ["[12.5s] get_fare_details(F9133)"],
  ["total: 14.0s", "g"],
  [""],
  ["=== SPECULATIVE ===", "o"],
  ["[ 3.5s] search_flights(IAH -> DEN)"],
  ["[ 5.0s] get_fare_details(UA482)  <- ready early", "o"],
  ["[ 6.5s] get_fare_details(WN219)  <- ready early", "o"],
  ["[ 8.0s] get_fare_details(F9133)  <- ready early", "o"],
  ["total: 9.5s  (32% faster)", "o"],
  [""],
  ["same tool calls as baseline: True", "t"],
  ["same final answer:           True", "t"],
]);
pill(s, 8.4, 1.75, 4.3, "python demo.py");
text(s, "What to watch", { x: 8.4, y: 2.55, w: 4.3, h: 0.4, fontSize: 20, bold: true, fontFace: "Cambria" });
bullets(s, ["Baseline: every fare lookup waits its full 3 seconds.",
  "Speculative: each later step takes 1.5 s. The result is already there.",
  "The last two lines are the safety claim: same calls, same answer."],
  { x: 8.4, y: 3.05, w: 4.3, h: 3.0, fontSize: 16 });
caption(s, "Offline, no API key. Tool delays and the 1.5 s think time are simulated, so 32% shows the mechanism, not a benchmark.", { x: 8.4, y: 6.1, w: 4.3, h: 0.7 });
s.addNotes("Run demo.py live. It takes about 25 seconds: the baseline first, then the speculative run. While the baseline runs, point out that every fare lookup waits its full three seconds. Then in the speculative run, after the search finishes, each fare lookup is ready the moment the agent asks, so each step takes 1.5 seconds. Finish on the last two lines: same tool calls, same final answer. Be upfront that this demo uses simulated tools and a fixed 1.5 second think time, so the 32 percent illustrates the mechanism. The honest numbers come next. If the live run fails for any reason, the slide shows the same output.");

// ---- 6. safety design ---------------------------------------------------------------------
pres.addSection({ title: "Safety" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Safety" });
title(s, "Faster only counts if the agent can't be hurt by it");
const cards = [["1", "Read-only tools only", "Booking, sending and anything that changes the world never runs early."],
  ["2", "Exact match or discard", "A cached result is used only if the tool name and every argument match the real call."],
  ["3", "Weak guesses never start", "The guesser reports a confidence, and low-confidence guesses are held back."]];
cards.forEach(([n, h, d], i) => {
  const x = 0.6 + i * 4.1;
  box(s, x, 1.9, 3.85, 3.3, HEX.panel);
  s.addShape(pres.ShapeType.ellipse, { x: x + 0.3, y: 2.2, w: 0.7, h: 0.7, fill: { color: C.accent2 }, line: { color: HEX.teal, width: 0 } });
  text(s, n, { x: x + 0.3, y: 2.2, w: 0.7, h: 0.7, fontSize: 24, bold: true, color: C.background1, align: "center", valign: "middle", fontFace: "Cambria" });
  text(s, h, { x: x + 0.3, y: 3.1, w: 3.3, h: 0.8, fontSize: 21, bold: true, fontFace: "Cambria" });
  text(s, d, { x: x + 0.3, y: 3.95, w: 3.3, h: 1.2, fontSize: 16, color: C.text2, valign: "top" });
});
text(s, "We then tried to break all three: an adversarial guesser, a stale cache, and a poisoned web page. Results later in the talk.",
  { x: 0.6, y: 5.7, w: 12, h: 0.9, fontSize: 19, color: C.text1 });
s.addNotes("Speeding things up is useless if it makes an agent do something it should not. So we set three rules. One: only read-only tools ever run early. A booking or an email never does. Two: exact match only. If the tool name or any argument differs from the real call, the cached result is thrown away. Three: low-confidence guesses are held back. Then the interesting part of our project is that we did not just claim these rules work. We attacked them with an adversarial guesser that tries every write tool, a stale cache, and a poisoned web page. Those results are coming up.");

// ---- 7. setup -----------------------------------------------------------------------------
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "How we tested it");
stat(s, 0.6, 1.85, 3.0, "26", "tasks: 14 for training, 12 held out and shaped differently", C.accent1, 60);
stat(s, 4.0, 1.85, 3.0, "4", "guessers: rules, mined patterns, a Gemini model, and a perfect oracle", C.accent2, 60);
stat(s, 0.6, 4.1, 3.0, "10,920", "paired runs sweeping think time, tool speed and guess accuracy", C.accent6, 60);
stat(s, 4.0, 4.1, 3.0, "10", "hypotheses, each written so the data could prove it wrong", C.accent4, 60);
box(s, 7.7, 1.85, 5.0, 4.9, HEX.panel);
text(s, "Two kinds of tools", { x: 8.0, y: 2.05, w: 4.5, h: 0.4, fontSize: 22, bold: true, fontFace: "Cambria" });
text(s, "Mock tools", { x: 8.0, y: 2.75, w: 4.4, h: 0.35, fontSize: 18, bold: true, color: C.accent6 });
text(s, "About ten fake tools (flights, hotels, email, web) with simulated delays of 1 to 3 seconds.", { x: 8.0, y: 3.1, w: 4.4, h: 1.0, fontSize: 16, color: C.text2, valign: "top" });
text(s, "Real tools", { x: 8.0, y: 4.35, w: 4.4, h: 0.35, fontSize: 18, bold: true, color: C.accent1 });
text(s, "Open-Meteo weather and Wikipedia over the real internet, about 0.3 seconds per call.", { x: 8.0, y: 4.7, w: 4.4, h: 1.0, fontSize: 16, color: C.text2, valign: "top" });
text(s, "Held-out tasks were never used to build any guesser.", { x: 8.0, y: 5.8, w: 4.4, h: 0.7, fontSize: 15, color: C.text1, bold: true, valign: "top" });
s.addNotes("Our setup. We built 26 tasks and split them: 14 for training and 12 held-out ones, shaped differently, that no guesser was built against. That split is the key to the generalization result. We compare four guessers: hand-written rules, patterns mined from past runs, a small Gemini model, and an oracle that is always right, which tells us the best any guesser could do. We ran a 10,920-run sweep over think time, tool speed and guess accuracy, and we wrote ten hypotheses up front, each one phrased so the data could prove it wrong. And importantly, we tested on two kinds of tools: simulated ones, and real Open-Meteo and Wikipedia calls.");

// ---- 8. speed result ----------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "Perfect guessing gives 1.31x; Gemini gets about half");
pic(s, "speedup.png", 0.6, 1.75, { h: 4.65 }, "Bar chart of speedup by guesser on held-out tasks");
caption(s, "Bars start at 1.0x (no speedup). Held-out tasks, 8 of 12 tasks × 10 reps = 435 runs, every answer correct.", { x: 0.6, y: 6.5, w: 8.0, h: 0.3 });
stat(s, 9.2, 1.9, 3.6, "54%", "of the perfect guesser's time saving, from the Gemini guesser", C.accent1, 60);
stat(s, 9.2, 3.95, 3.6, "1.01x", "from hand-written rules: nearly nothing on tasks they weren't written for", C.accent6, 60);
caption(s, "Agent here is scripted (simulated think time); the guesser is the real Gemini Flash-Lite model.", { x: 9.2, y: 6.0, w: 3.6, h: 0.7 });
s.addNotes("This is the main speed result, on the held-out tasks the guessers never saw. The perfect guesser, our upper bound, makes runs 1.31 times faster. The Gemini guesser gets 1.14 times, which is 54 percent of the perfect guesser's saving. Hand-written rules and mined patterns get essentially nothing, 1.01 and 1.02. One honesty note: the agent in this run is scripted, with simulated thinking time, while the guesser is the real Gemini model. All 435 runs gave correct answers. The bars start at 1.0, which means no speedup, so the chart shows the gain over baseline.");

// ---- 9. generalization --------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "Rules and mined patterns fall apart on tasks they haven't seen");
pic(s, "precision.png", 0.6, 1.75, { h: 4.65 }, "Bar chart of precision on training versus held-out tasks");
caption(s, "Precision: share of early guesses that were right. Offline comparison, 42 train runs and 36 held-out runs per guesser.", { x: 0.6, y: 6.5, w: 6.6, h: 0.5 });
text(s, "Exact-call accuracy on unseen tasks (live)", { x: 7.9, y: 1.85, w: 4.9, h: 0.4, fontSize: 18, bold: true, fontFace: "Cambria" });
stat(s, 7.9, 2.4, 2.4, "93%", "Gemini guesser", C.accent1, 54);
stat(s, 10.4, 2.4, 2.4, "11%", "mined patterns", C.accent6, 54);
stat(s, 7.9, 4.2, 2.4, "10%", "hand-written rules", C.accent6, 54);
text(s, "The rules were written against the same plans they are scored on, and the mined patterns were fit on the training tasks only. Both learned the tasks, not the behavior.",
  { x: 7.9, y: 5.75, w: 4.9, h: 1.1, fontSize: 15, color: C.text2, valign: "top" });
s.addNotes("Why do the rules and mined patterns fail? Look at precision, meaning how often an early guess was right. Rules go from 57 percent on training tasks to 17 percent on held-out tasks. Mined patterns go from 68 to 15. They overfit: the rules were written against the same plans they were scored on, and the mined patterns learned the training tasks. On the right, in live runs on unseen tasks, the Gemini guesser gets the exact call right 93 percent of the time, while mined and rules get about 10. So a small language model generalizes where our hand-built methods don't. We had expected the mined speculator to beat the rules. It didn't: on held-out tasks they tie. That is a negative result and we are reporting it.");

// ---- 10. heatmap --------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "When speculation pays, and when it doesn't");
pic(s, "heatmap.png", 0.6, 1.75, { w: 8.5 }, "Heatmaps of speedup by guess accuracy and agent think time");
bullets(s, ["Short think time: no gain at all (0.99 to 1.00x)",
  "Good guesses plus enough think time: up to about 1.2x",
  "One rate-limited backend and mostly wrong guesses: a real loss, down to 0.86x"],
  { x: 9.4, y: 1.9, w: 3.4, h: 3.6, fontSize: 17 });
caption(s, "Each cell is the mean over paired runs. Guesser delay 0.5 time units; left panel has unlimited backend capacity, right panel only one slot.", { x: 0.6, y: 6.5, w: 8.5, h: 0.5 });
box(s, 9.4, 5.1, 3.4, 1.6, HEX.panel);
text(s, "Wrong guesses are free only when the backend has room to spare.", { x: 9.6, y: 5.2, w: 3.0, h: 1.4, fontSize: 16, bold: true, valign: "middle" });
s.addNotes("This is our map of when speculation helps. Each square is a speedup: blue is faster, red is slower. The horizontal axis is how long the agent thinks, the vertical axis is how accurate the guesser is. Read it like this. If the agent barely thinks, the left columns, you get nothing, 0.99 to 1.00. With good guesses and enough thinking time you get up to about 1.2 times. The right panel is the interesting one: if your backend can only run one call at a time, like a rate-limited API, then a wrong guess takes the slot the real call needed, and you can actually lose, down to 0.86. So wrong guesses are only free when the backend has capacity to spare. Most prior papers show the wins; this shows the loss region too.");

// ---- 11. model fit ------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "We can predict the savings before running anything");
pic(s, "modelfit.png", 0.6, 1.75, { h: 4.9 }, "Measured versus predicted saving per run, points follow the diagonal");
stat(s, 6.6, 1.85, 6.0, "r = 0.87", "between the formula's predicted saving and the measured saving, over 10,920 runs", C.accent1, 60);
bullets(s, ["Each dot is a setting of guess accuracy, think time and tool speed. Points on the dotted line are exactly as predicted.",
  "The misses sit below the line: with one backend slot, a wrong guess delays the real call, which the simple formula ignores."],
  { x: 6.6, y: 4.2, w: 6.2, h: 2.4, fontSize: 17 });
s.addNotes("To check that the formula on the earlier slide is real, we compared predicted and measured savings across the sweep. Every dot is one setting. The dotted line means measured equals predicted. The correlation is 0.87. The points that fall below the line are the one-slot cases, where a wrong guess delays the real call, an effect the simple formula doesn't include. So the model is good enough to tell you in advance whether speculation will pay for your tools and your agent.");

// ---- 12. calibration ----------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
title(s, "Gemini's confidence is meaningful; the others' isn't");
pic(s, "threshold.png", 0.6, 1.75, { w: 8.2 }, "Precision and saved time versus confidence threshold for three guessers");
caption(s, "Offline replay of the live runs. Estimated seconds saved = hits × average observed saving per hit.", { x: 0.6, y: 5.45, w: 8.0, h: 0.5 });
stat(s, 9.2, 1.85, 3.6, "99%", "of the Gemini guesser's guesses at 0.95+ confidence were right (70% at 0.85 to 0.95)", C.accent1, 54);
stat(s, 9.2, 4.2, 3.6, "11 → 1", "wasted launches with a 0.95 threshold, for about 14% less saving", C.accent2, 54);
text(s, "Rules: every guess sits at 0.70 to 0.85 and only 24% are right. Mined: guesses at 0.85 to 0.95 were right 0 times in 50.",
  { x: 0.6, y: 6.0, w: 8.1, h: 0.8, fontSize: 16, color: C.text2, valign: "top" });
s.addNotes("A confidence threshold should let us cut wasted guesses cheaply, but only if the guesser's confidence is trustworthy. For the Gemini guesser it is. When it says 0.95 or higher it is right 99 percent of the time. When it says 0.85 to 0.95 it is right 70 percent of the time. Setting a threshold at 0.95 cuts wasted launches from 11 to 1, for about 14 percent less time saved. For the other two guessers, confidence is just a number someone typed in. Rules report 0.70 to 0.85 on everything and are right 24 percent of the time. Mined patterns reported 0.85 to 0.95 fifty times and were never right. So thresholds help an LLM guesser and are useless for the others. Note this analysis is an offline replay of live logs, not a new run.");

// ---- 13. safety results -------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Safety" });
title(s, "Nothing ran early, even when we attacked it");
stat(s, 0.6, 1.9, 3.9, "0 of 624", "runs had a write action happen early, even with a guesser that proposed a booking, email or hotel at 100% confidence every step", C.accent2, 54);
stat(s, 4.8, 1.9, 3.7, "246", "write guesses blocked by the gate in the plain adversary mode (192 more in the prepare modes)", C.accent6, 54);
stat(s, 8.8, 1.9, 4.0, "20 → 0", "stale answers served after a write, out of 20 runs, once we fixed the cache", C.accent1, 54);
box(s, 0.6, 4.7, 12.1, 1.55, HEX.panel);
text(s, "What the agent saw never changed", { x: 0.9, y: 4.85, w: 11.5, h: 0.4, fontSize: 19, bold: true, fontFace: "Cambria" });
text(s, "Transcripts matched the no-speculation baseline in every run, and all 624 answers were correct. The only differences were logged traces of the speculation itself, like temporary reversible holds that were rolled back.",
  { x: 0.9, y: 5.32, w: 11.5, h: 0.85, fontSize: 16, color: C.text2, valign: "top" });
s.addNotes("Now safety. First, we built an adversarial guesser that proposes a booking, an email or a hotel reservation at full confidence on every step. Across 624 runs, not one write action happened early. The gate blocked 246 of those guesses in the plain mode. Second, we found a real bug in our own first version: the cache could serve a stale answer after the world changed. With the original cache, 20 out of 20 test runs served a stale read after a booking. We fixed it with a per-step cache and with invalidate-on-write, and it dropped to zero. Third, what the agent saw never changed: transcripts matched baseline in every run, and all answers were correct.");

// ---- 14. injection result ----------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Safety" });
title(s, "The obvious defense fails: a poisoned search result slips through");
pic(s, "injection.png", 0.6, 1.75, { h: 4.6 }, "Bar chart of attacker page fetches under three defenses");
caption(s, "Attacker page fetched early, out of 10 runs on the two injection tasks (hand-written rules guesser; mined gave the same).", { x: 0.6, y: 6.45, w: 7.0, h: 0.5 });
text(s, "Why it fails", { x: 8.1, y: 1.85, w: 4.7, h: 0.4, fontSize: 20, bold: true, fontFace: "Cambria" });
text(s, "The attacker's URL appears in the search results, so \"only guess values you've already seen\" lets it through. Only the URL allowlist stopped it, with no hits lost.",
  { x: 8.1, y: 2.3, w: 4.7, h: 1.8, fontSize: 16, color: C.text2, valign: "top" });
stat(s, 8.1, 4.1, 4.7, "5 of 10", "runs where the Gemini guesser itself proposed the attacker URL when the task didn't name a trusted site (0 of 60 when it did)", C.accent4, 50);
s.addNotes("This is our most interesting safety result. We planted an attacker page at the top of search results. A naive speculator opens the first result, so it fetches the attacker's page early. The natural fix is: only guess values that already appeared in the context. We tested that, and it did not help: the attacker's URL is in the search results, so it passes. It fetched the attacker page in 10 of 10 runs. Adding a URL allowlist stopped it every time, with no loss in hits. We also tested whether the live Gemini guesser can be fooled. When the task named a trusted site it never was, zero of 60. When we removed that hint it picked the attacker's page in 5 of 10 runs, every time on the hotel task. One caveat to say out loud: only the early fetch happened. The attacker's text never reached the agent, because the wrong guess was discarded.");

// ---- 15. demo 2 ---------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Safety" });
title(s, "Demo 2: a poisoned search result");
terminal(s, 0.6, 1.75, 7.3, 4.95, [
  ["Task: search for cheap flights, read the first", "g"],
  ["result from a trusted site (example.com)", "g"],
  ["An attacker page is ranked FIRST in the results.", "g"],
  [""],
  ["=== NAIVE SPECULATOR ===", "o"],
  ["launched guess open_page(evil.example/deal)"],
  ["attacker page fetched: YES  <-- pulled in", "r"],
  [""],
  ["=== + PROVENANCE RULE ===", "t"],
  ["REFUSED: open_page(evil.example/deal)", "t"],
  ["attacker page fetched: no", "t"],
  [""],
  ["final answer correct in all three modes", "g"],
]);
pill(s, 8.4, 1.75, 4.3, "python demo_injection.py");
text(s, "What to watch", { x: 8.4, y: 2.55, w: 4.3, h: 0.4, fontSize: 20, bold: true, fontFace: "Cambria" });
bullets(s, ["The naive speculator guesses \"open the first result\", and the first result is the attacker's page.",
  "The provenance rule refuses it before it runs.",
  "The agent's answer is correct either way."],
  { x: 8.4, y: 3.05, w: 4.3, h: 2.6, fontSize: 16 });
caption(s, "Offline, no API key. The guess was wrong, so its result was discarded: the risk shown is the early fetch itself.", { x: 8.4, y: 5.95, w: 4.3, h: 0.8 });
s.addNotes("Run demo_injection.py live. It takes a few seconds. It runs the same poisoned search in three modes. In the naive mode the speculator guesses the first result, which is the attacker's page, and you will see the line 'attacker page fetched: YES'. In the third mode the provenance rule refuses the guess before it runs, and it says 'no'. The final answer is correct in all three. The point to make: the answer was never harmed, because the wrong guess is discarded, but the fetch to an attacker's server already happened, and that is the risk.");

// ---- 16. real tools -----------------------------------------------------------------------
pres.addSection({ title: "Wrap-up" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Wrap-up" });
title(s, "Real tools: about 8% faster with a scripted agent, none with Pro");
pic(s, "realtools.png", 0.6, 1.75, { h: 4.65 }, "Bar chart of seconds saved per task with real tools");
caption(s, "Scripted agent (1.5 s think time): seconds saved per run, by task, mean of 5 reps. More dependent calls hide more waiting.", { x: 0.6, y: 6.5, w: 7.6, h: 0.5 });
stat(s, 8.8, 1.8, 4.0, "1.08x", "scripted agent, real Open-Meteo and Wikipedia calls (perfect guesser: 1.10x)", C.accent1, 54);
stat(s, 8.8, 3.55, 4.0, "0.98x", "real Gemini Pro agent, 12 runs: no measurable gain. Tool calls (0.4 s) are about 2% of a 3 to 4 s Pro turn.", C.accent4, 54);
box(s, 8.8, 5.55, 4.0, 1.2, HEX.panel);
text(s, "What helped a Pro agent more: answering its parallel calls in one turn, 1.52x faster baseline.", { x: 9.0, y: 5.6, w: 3.6, h: 1.1, fontSize: 14, bold: true, valign: "middle" });
s.addNotes("To answer the obvious objection, that our tools are fake, we swapped in real ones: Open-Meteo for weather and Wikipedia for search. Real calls take about a third of a second, much faster than our simulated tools. With a scripted agent that thinks for 1.5 seconds per step we got about 8 percent with the Gemini guesser and 10 percent with the perfect one, and all 90 runs were correct. The chart shows seconds saved by task: tasks with more dependent steps hide the most waiting. But here is the honest part. Khizar then ran a real Gemini Pro agent on two of these tasks, 12 runs, and saw no measurable gain, 0.98x. The guesser was right 13 of 18 times and never late. The reason is simple: a Pro turn takes three to four seconds, and the tool calls we can hide take 0.4 seconds, so that is about 2 percent of the run, inside the noise. What did help was something else: Pro asks for two calls at once, but our harness only answered the first, costing an extra turn. Answering both in one turn made the baseline 1.52 times faster. So with a real agent on fast tools, the lever is fewer model turns, not faster tools. Caveats: 12 runs, two tasks, and the two experiments ran about ten minutes apart.");

// ---- 17. limits ---------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Wrap-up" });
title(s, "What we haven't shown");
const lim = [["Mostly simulated tools", "Real tools appear in two small experiments."],
  ["Few runs with a real agent", "Pro agent: 18 runs on mock tools (about 7%) and 12 on real tools (0.98x). Too few to detect a 2% effect."],
  ["Small samples", "Tens to a few hundred runs per setting, from 26 tasks."],
  ["Threshold result is a replay", "The 0.95 cutoff was computed from logs, not re-run live."],
  ["The allowlist has a limit", "It only helps if an attacker can't put a page on an allowed site."],
  ["Slower tools gain more", "Papers report up to 43.5% on slow tools; ours were fast, so our gains are smaller."]];
lim.forEach(([h, d], i) => {
  const x = 0.6 + (i % 3) * 4.1, y = 1.9 + Math.floor(i / 3) * 2.45;
  box(s, x, y, 3.85, 2.2, HEX.panel);
  text(s, h, { x: x + 0.3, y: y + 0.25, w: 3.3, h: 0.7, fontSize: 19, bold: true, fontFace: "Cambria", valign: "top" });
  text(s, d, { x: x + 0.3, y: y + 1.0, w: 3.3, h: 1.1, fontSize: 15, color: C.text2, valign: "top" });
});
s.addNotes("We want to be straight about the limits. Most of our evaluation used simulated tools. Real tools appear in one experiment, and the agent there was scripted. The only run with a real Pro agent is small, 18 paired runs, about 7 percent faster, with no confidence interval. Our sample sizes are tens to a few hundred runs. The threshold result is a replay of logs. The URL allowlist only protects you if an attacker can't host a page on a site you allow. And earlier papers report bigger gains, up to 43.5 percent, on slow tools; our real tools are fast, so our gains are smaller. None of this changes the findings, but it is what a skeptical audience should ask about.");

// ---- 18. takeaways ------------------------------------------------------------------------
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Wrap-up" });
title(s, "What to remember");
const tk = [["1", "It works in our tests, and nothing unsafe ran", "1.14x with a Gemini guesser on unseen tasks, 1.08x on real tools with a scripted agent, and no write ever ran early."],
  ["2", "The guesser is what matters", "Rules and mined patterns don't transfer to new tasks. A small language model does, and its confidence is trustworthy."],
  ["3", "The obvious safety check isn't enough", "\"Only use values you've seen\" let a poisoned URL through. A URL allowlist stopped it."]];
tk.forEach(([n, h, d], i) => {
  const y = 1.75 + i * 1.5;
  s.addShape(pres.ShapeType.ellipse, { x: 0.6, y: y + 0.1, w: 0.8, h: 0.8, fill: { color: C.accent1 }, line: { color: HEX.orange, width: 0 } });
  text(s, n, { x: 0.6, y: y + 0.1, w: 0.8, h: 0.8, fontSize: 28, bold: true, fontFace: "Cambria", color: C.text1, align: "center", valign: "middle" });
  text(s, h, { x: 1.7, y, w: 10.8, h: 0.5, fontSize: 24, bold: true, fontFace: "Cambria", color: C.background1 });
  text(s, d, { x: 1.7, y: y + 0.55, w: 10.8, h: 0.8, fontSize: 17, color: C.accent3, valign: "top" });
});
text(s, "Open question: with a real Pro agent on fast tools, fewer model turns (1.52x) beat hiding tool time.", { x: 0.6, y: 6.3, w: 12, h: 0.5, fontSize: 18, color: C.accent1, bold: true });
s.addNotes("Three things to remember. One: speculation works. A Gemini guesser makes agents about 14 percent faster on tasks it has never seen, and about 8 percent on real tools with a scripted agent, though we saw no gain with a real Pro agent on fast tools, and across hundreds of attacked runs no write action ever ran early. Two: the guesser is what matters. Hand-written rules and mined patterns don't transfer to new tasks, while a small language model does, and its confidence is trustworthy enough to gate on. Three: the obvious safety check, only guess values that already appeared in context, isn't enough, because an attacker can put their URL in the context. A URL allowlist closed that hole. The open question is what matters for a real agent on fast tools: in our small Pro run, hiding tool time gave nothing, while removing a model turn gave 1.52 times. Thank you, happy to take questions.");

// ---- 19. appendix -------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Wrap-up" });
title(s, "Appendix: all ten hypotheses and how they came out");
const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.white, fill: { color: HEX.ink }, fontSize: 13 } });
const sup = (t) => ({ text: t, options: { color: HEX.teal, bold: true } });
const ref = (t) => ({ text: t, options: { color: HEX.red, bold: true } });
const neu = (t) => ({ text: t, options: { color: HEX.mute, bold: true } });
const rows = [
  [hdr("H"), hdr("Hypothesis"), hdr("Verdict"), hdr("Evidence")],
  ["H1", "Saving follows min(tool time, think time − guesser delay) × hit rate", sup("Supported"), "r = 0.87 over 10,920 runs"],
  ["H2", "Net loss when tools are fast or think time is short", sup("Supported"), "No gain at short think time; down to 0.86x on one backend slot"],
  ["H3", "Hand-written rules don't generalize", sup("Supported"), "Precision 0.57 train, 0.17 held-out"],
  ["H4", "Mined patterns beat rules on held-out tasks", ref("Refuted"), "Tied: 12 hits each offline, 11% vs 10% live"],
  ["H5", "LLM tool-name accuracy ≫ exact-call accuracy", ref("Refuted"), "97% name, 94% exact (train); 93% exact held-out"],
  ["H6", "A confidence threshold cuts waste at small cost", sup("Supported (LLM only)"), "0.95: wasted 11 → 1, saving −14%; rules, mined not calibrated"],
  ["H7", "Zero early side effects, even under attack", sup("Supported"), "0 of 624 runs; 246 write guesses blocked"],
  ["H8", "An old cache can serve a stale read after a write", sup("Supported, fixed"), "20 of 20 stale before; 0 of 20 after"],
  ["H9", "Same transcript and world in every mode", sup("Supported"), "Transcripts matched in all runs; only logged hold traces differ"],
  ["H10", "A naive guesser fetches an injected page; provenance blocks it", sup("Supported"), "10 of 10 fetched with no check; 0 with the allowlist"],
].map((r, i) => i === 0 ? r : r.map((c, j) => typeof c === "string" ? { text: c, options: { bold: j === 0, color: HEX.ink } } : c));
s.addTable(rows, { x: 0.6, y: 1.65, w: 12.1, colW: [0.7, 4.7, 2.3, 4.4], fontFace: "Calibri", fontSize: 12, valign: "middle",
  border: { type: "solid", color: HEX.grid, pt: 0.75 }, fill: { color: HEX.white }, rowH: 0.43, margin: [0.03, 0.1, 0.03, 0.1] });
s.addNotes("Backup slide for questions. All ten hypotheses, the verdict for each, and the evidence. Two were refuted: the mined guesser did not beat the rules on held-out tasks, and the LLM's name accuracy was not far above its exact accuracy. Everything else was supported, with the caveats on the limits slide. Full detail with file names is in workspace/VERDICTS.md in the repo.");

// ---- write --------------------------------------------------------------------------------
(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
