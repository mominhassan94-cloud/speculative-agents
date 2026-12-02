"""Draws the four bar charts used in the deck as PNGs (presentation/charts/). Numbers come from workspace/VERDICTS.md.

    .venv/bin/python presentation/make_charts.py
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTE, ORANGE, TEAL, GREY, RED, SLATE = "#13202F", "#4A5868", "#FF6B35", "#1F7A8C", "#9AA5B1", "#C0392B", "#5B6C8F"
plt.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 15, "text.color": INK,
                     "axes.edgecolor": GREY, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE})
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(OUT, exist_ok=True)


def clean(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.tick_params(axis="x", length=0, labelsize=14)


SIZES = {}


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, transparent=False, facecolor="white", bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    from PIL import Image
    SIZES[name] = Image.open(path).size


# 1. speedup on held-out tasks (live Gemini guesser, scripted agent)
fig, ax = plt.subplots(figsize=(8.2, 4.7))
labels = ["Perfect\nguesser", "Gemini\nguesser", "Gemini +\ncontext check", "Mined\npatterns", "Hand-written\nrules"]
vals = [1.31, 1.14, 1.15, 1.02, 1.01]
bars = ax.bar(labels, [v - 1 for v in vals], bottom=1, color=[INK, ORANGE, ORANGE, GREY, GREY], width=0.62)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.2f}x", ha="center", va="bottom", fontsize=17, fontweight="bold", color=INK)
ax.axhline(1.0, color=MUTE, lw=1.2, ls=(0, (4, 3)))
ax.set_ylim(0.995, 1.37)
clean(ax)
save(fig, "speedup.png")

# 2. precision, train vs held-out
fig, ax = plt.subplots(figsize=(6.8, 4.7))
x = [0, 1]
w = 0.34
tr, ho = [0.57, 0.68], [0.17, 0.15]
b1 = ax.bar([i - w / 2 - 0.02 for i in x], tr, w, color=GREY, label="Training tasks")
b2 = ax.bar([i + w / 2 + 0.02 for i in x], ho, w, color=ORANGE, label="Held-out tasks")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.015, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=16, fontweight="bold")
ax.set_xticks(x, ["Hand-written rules", "Mined patterns"])
ax.set_ylim(0, 0.95)
ax.legend(frameon=False, loc="upper right", fontsize=14, labelcolor=MUTE)
clean(ax)
save(fig, "precision.png")

# 3. attacker page fetched, out of 10
fig, ax = plt.subplots(figsize=(7.2, 4.6))
labels = ["No check", "Only use values\nalready in context", "Context check +\nURL allowlist"]
vals = [10, 10, 0]
bars = ax.bar(labels, vals, color=[RED, RED, TEAL], width=0.58)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, max(v, 0) + 0.25, f"{v} of 10", ha="center", va="bottom", fontsize=18, fontweight="bold",
            color=TEAL if v == 0 else RED)
ax.set_ylim(0, 12.2)
clean(ax)
save(fig, "injection.png")

# 4. real tools: seconds saved per task, perfect vs Gemini guesser
fig, ax = plt.subplots(figsize=(7.8, 4.7))
tasks = ["weather\n3 cities", "weather\n2 cities", "Wikipedia\ntop 3", "Wikipedia\n2 searches", "weather +\nWikipedia", "Wikipedia\n1 search"]
orc = [1.77, 1.07, 0.77, 0.74, 0.73, 0.09]
llm = [1.44, 1.05, 0.66, 0.76, 0.36, 0.07]
x = range(len(tasks))
w = 0.38
b1 = ax.bar([i - w / 2 - 0.01 for i in x], orc, w, color=INK, label="Perfect guesser")
b2 = ax.bar([i + w / 2 + 0.01 for i in x], llm, w, color=ORANGE, label="Gemini guesser")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.03, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=11, color=INK)
ax.set_xticks(list(x), tasks)
ax.tick_params(axis="x", labelsize=12)
ax.set_ylim(0, 2.1)
ax.legend(frameon=False, loc="upper right", fontsize=14, labelcolor=MUTE)
clean(ax)
ax.tick_params(axis="x", labelsize=12)
save(fig, "realtools.png")

# 5-7: figures re-drawn from the committed data with larger type for a projector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import math  # noqa: E402

import plots  # noqa: E402
import exp_calibration as ec  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

plt.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 15, "text.color": INK, "axes.grid": False,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                     "axes.edgecolor": GREY, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
                     "axes.spines.top": False, "axes.spines.right": False})
sweep = plots._load("workspace/results/sweep_20261124.csv")

# 5. break-even heatmaps
rows = [r for r in sweep if r["s"] == 0.5]
Ts, ps = sorted({r["T"] for r in rows}), sorted({r["p"] for r in rows})
cmap = LinearSegmentedColormap.from_list("gl", [RED, "#F1F3F6", TEAL])
norm = TwoSlopeNorm(vmin=0.8, vcenter=1.0, vmax=1.3)
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.3), sharey=True)
for ax, slots, ttl in zip(axes, (0, 1), ("Unlimited backend", "One backend slot")):
    cells = plots._cells([r for r in rows if r["slots"] == slots], lambda r: (r["p"], r["T"]))
    grid = [[math.exp(sum(math.log(r["base_seconds"] / r["seconds"]) for r in cells[(p, T)]) / len(cells[(p, T)])) for T in Ts] for p in ps]
    im = ax.imshow(grid, origin="lower", cmap=cmap, norm=norm, aspect="auto")
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=12, color=INK)
    ax.set_xticks(range(len(Ts)), [f"{T:g}" for T in Ts], fontsize=13)
    ax.set_yticks(range(len(ps)), [f"{p:g}" for p in ps], fontsize=13)
    ax.set_xlabel("agent think time (units)", fontsize=14)
    ax.set_title(ttl, loc="left", fontsize=16, color=INK, pad=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
axes[0].set_ylabel("guess accuracy", fontsize=14)
cb = fig.colorbar(im, ax=axes, shrink=0.9, pad=0.02)
cb.set_label("speedup (x)", color=MUTE, fontsize=13)
cb.outline.set_visible(False)
cb.ax.tick_params(labelsize=12)
save(fig, "heatmap.png")

# 6. model vs measurement
fig, ax = plt.subplots(figsize=(5.6, 5.0))
for slots, color, label in ((0, TEAL, "unlimited backend"), (1, ORANGE, "one backend slot")):
    cells = plots._cells([r for r in sweep if r["slots"] == slots], lambda r: (r["s"], r["p"], r["T"]))
    xs = [sum(r["predicted"] for r in rs) / len(rs) for rs in cells.values()]
    ys = [sum(r["saved"] for r in rs) / len(rs) for rs in cells.values()]
    ax.scatter(xs, ys, s=46, color=color, edgecolor="white", linewidth=1, label=label, zorder=3)
lo, hi = -3, 5
ax.plot([lo, hi], [lo, hi], color=MUTE, lw=1.4, ls=(0, (4, 3)), zorder=2)
ax.text(4.9, 2.6, "measured =\npredicted", color=MUTE, fontsize=13, ha="right", va="top", linespacing=1.1)
ax.axhline(0, color=GREY, lw=0.9)
ax.set_xlabel("predicted saving per run", fontsize=14)
ax.set_ylabel("measured saving per run", fontsize=14)
ax.tick_params(labelsize=13)
ax.legend(frameon=False, loc="upper left", fontsize=14, labelcolor=MUTE)
save(fig, "modelfit.png")

# 7. confidence thresholds (offline replay of the live logs)
runs = ec.load()
res = {}
for name in ("llm", "rules", "mined"):
    guesses, real_ro, mean_saved = ec.collect(runs, ec.GUESSERS[name])
    ro = [g for g in guesses if g[2]]
    rws = []
    for th in ec.THETAS:
        sel = [g for g in ro if g[0] >= th]
        hits = sum(g[1] for g in sel)
        rws.append((th, len(sel), len(sel) - hits, hits / len(sel) if sel else float("nan"), hits * mean_saved))
    res[name] = rws
style = {"llm": (ORANGE, "Gemini guesser"), "rules": (SLATE, "Rules"), "mined": (GREY, "Mined")}
fig, ax = plt.subplots(1, 2, figsize=(9.6, 4.3))
for name, rws in res.items():
    c, lab = style[name]
    live = [r for r in rws if r[1]]
    ax[0].plot([r[0] for r in live], [r[3] for r in live], marker="o", ms=6, lw=2.4, color=c, label=lab)
    ax[1].plot([r[2] for r in rws], [r[4] for r in rws], marker="o", ms=6, lw=2.4, color=c, label=lab)
ax[0].set(xlabel="confidence threshold", ylabel="precision", ylim=(0, 1.08))
ax[1].set(xlabel="wasted launches", ylabel="estimated seconds saved")
ax[0].legend(frameon=False, loc="center right", fontsize=14, labelcolor=MUTE)
for a in ax:
    a.xaxis.label.set_size(14)
    a.yaxis.label.set_size(14)
    a.tick_params(labelsize=13)
fig.tight_layout(w_pad=2.5)
save(fig, "threshold.png")

with open(os.path.join(OUT, "sizes.json"), "w") as f:
    json.dump(SIZES, f)

print("wrote charts to", OUT)
