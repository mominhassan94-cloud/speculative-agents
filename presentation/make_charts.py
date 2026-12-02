"""Draws the charts used in the deck as transparent PNGs (presentation/charts/), sized for a 10 x 5.625 in slide.
Numbers come from workspace/VERDICTS.md and the committed result CSVs.

    .venv/bin/python presentation/make_charts.py
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

INK, MUTE, VIOLET, BLUE, GREY, RED, SLATE = "#222222", "#555B66", "#7B61E0", "#3F86F0", "#C4C8D0", "#C0392B", "#8A8F9C"
plt.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 12, "text.color": INK,
                     "axes.edgecolor": GREY, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False})
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "charts")
os.makedirs(OUT, exist_ok=True)
SIZES = {}


def clean(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.tick_params(axis="x", length=0, labelsize=11)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=220, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    from PIL import Image
    SIZES[name] = Image.open(path).size


# 1. speed on all 12 held-out tasks (675 runs): live Gemini guesser, scripted agent
fig, ax = plt.subplots(figsize=(5.6, 3.5))
labels = ["Perfect\nguesser\n(best possible)", "Our Gemini\nguesser", "Hand-written\nrules", "Patterns learned\nfrom past runs"]
vals = [1.27, 1.13, 1.04, 1.03]
bars = ax.bar(labels, [v - 1 for v in vals], bottom=1, color=[INK, VIOLET, GREY, GREY], width=0.6)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.008, f"{v:.2f}x", ha="center", va="bottom", fontsize=14, fontweight="bold", color=INK)
ax.axhline(1.0, color=MUTE, lw=1.1, ls=(0, (4, 3)))
ax.set_ylim(0.997, 1.31)
clean(ax)
save(fig, "speedup.png")

# 2. offline precision, train vs held-out
fig, ax = plt.subplots(figsize=(4.8, 3.4))
x, w = [0, 1], 0.34
b1 = ax.bar([i - w / 2 - 0.02 for i in x], [0.57, 0.68], w, color=GREY, label="Tasks they were built for")
b2 = ax.bar([i + w / 2 + 0.02 for i in x], [0.17, 0.15], w, color=VIOLET, label="New tasks")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.015, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=13, fontweight="bold")
ax.set_xticks(x, ["Hand-written\nrules", "Patterns learned\nfrom past runs"])
ax.set_ylim(0, 0.95)
ax.legend(frameon=False, loc="upper right", fontsize=11, labelcolor=MUTE)
clean(ax)
save(fig, "precision.png")

# 3. attacker page fetched, out of 10
fig, ax = plt.subplots(figsize=(4.9, 3.3))
labels = ["No safety check", "Only use what\nthe agent has seen", "Seen + approved-\nwebsite list"]
vals = [10, 10, 0]
bars = ax.bar(labels, vals, color=[RED, RED, BLUE], width=0.58)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.25, f"{v} of 10", ha="center", va="bottom", fontsize=14, fontweight="bold", color=BLUE if v == 0 else RED)
ax.set_ylim(0, 12.2)
clean(ax)
save(fig, "injection.png")

# 4. the ladder: same idea, different agents and tools
fig, ax = plt.subplots(figsize=(5.8, 3.5))
labels = ["Fast real tools,\nscripted agent\n(90 runs)", "Fast real tools,\nreal Pro agent\n(12 runs)", "Slower tools,\nreal Pro agent\n(30 pairs)"]
vals = [1.08, 0.98, 1.09]
bars = ax.bar(labels, [v - 1 for v in vals], bottom=1, color=[GREY, INK, VIOLET], width=0.55)
for b, v in zip(bars, vals):
    y = v + 0.004 if v >= 1 else v - 0.004
    ax.text(b.get_x() + b.get_width() / 2, y, f"{v:.2f}x", ha="center", va="bottom" if v >= 1 else "top", fontsize=15, fontweight="bold")
ax.axhline(1.0, color=MUTE, lw=1.1, ls=(0, (4, 3)))
ax.text(2.45, 0.997, "no speedup", ha="right", va="top", fontsize=10, color=MUTE)
ax.set_ylim(0.955, 1.13)
clean(ax)
save(fig, "ladder.png")

# 8. the guesser journey: rules, then patterns learned from past runs, then a small Gemini model
fig, ax = plt.subplots(figsize=(5.4, 3.4))
labels = ["Hand-written\nrules", "Patterns learned\nfrom past runs", "Small Gemini\nmodel"]
vals = [1.04, 1.03, 1.13]
bars = ax.bar(labels, [v - 1 for v in vals], bottom=1, color=[GREY, GREY, VIOLET], width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.006, f"{v:.2f}x", ha="center", va="bottom", fontsize=15, fontweight="bold")
ax.axhline(1.27, color=INK, lw=1.2, ls=(0, (4, 3)))
ax.text(2.45, 1.275, "best possible: 1.27x", ha="right", va="bottom", fontsize=11, color=INK)
ax.axhline(1.0, color=MUTE, lw=1.0, ls=(0, (4, 3)))
ax.set_ylim(0.997, 1.32)
clean(ax)
save(fig, "guessers.png")

# figures redrawn from the committed data
sys.path.insert(0, os.path.join(HERE, ".."))
os.chdir(os.path.join(HERE, ".."))
import plots  # noqa: E402
import exp_calibration as ec  # noqa: E402

plt.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.grid": False,
                     "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
                     "axes.edgecolor": GREY, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
                     "axes.spines.top": False, "axes.spines.right": False})
sweep = plots._load("workspace/results/sweep_20261124.csv")

# 5. break-even heatmaps
rows = [r for r in sweep if r["s"] == 0.5]
Ts, ps = sorted({r["T"] for r in rows}), sorted({r["p"] for r in rows})
cmap = LinearSegmentedColormap.from_list("gl", [RED, "#F4F4F6", BLUE])
norm = TwoSlopeNorm(vmin=0.8, vcenter=1.0, vmax=1.3)
fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), sharey=True)
for ax, slots, ttl in zip(axes, (0, 1), ("Unlimited backend", "One backend slot")):
    cells = plots._cells([r for r in rows if r["slots"] == slots], lambda r: (r["p"], r["T"]))
    grid = [[math.exp(sum(math.log(r["base_seconds"] / r["seconds"]) for r in cells[(p, T)]) / len(cells[(p, T)])) for T in Ts] for p in ps]
    im = ax.imshow(grid, origin="lower", cmap=cmap, norm=norm, aspect="auto")
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9, color=INK)
    ax.set_xticks(range(len(Ts)), [f"{T:g}" for T in Ts], fontsize=10)
    ax.set_yticks(range(len(ps)), [f"{p:g}" for p in ps], fontsize=10)
    ax.set_xlabel("agent think time (units)", fontsize=10.5)
    ax.set_title(ttl, loc="left", fontsize=12, color=INK, pad=6)
    for sp in ax.spines.values():
        sp.set_visible(False)
axes[0].set_ylabel("guess accuracy", fontsize=10.5)
cb = fig.colorbar(im, ax=axes, shrink=0.9, pad=0.02)
cb.set_label("speedup (x)", color=MUTE, fontsize=10)
cb.outline.set_visible(False)
cb.ax.tick_params(labelsize=9)
save(fig, "heatmap.png")

# 6. model vs measurement
fig, ax = plt.subplots(figsize=(3.7, 3.4))
for slots, color, label in ((0, BLUE, "unlimited backend"), (1, VIOLET, "one backend slot")):
    cells = plots._cells([r for r in sweep if r["slots"] == slots], lambda r: (r["s"], r["p"], r["T"]))
    xs = [sum(r["predicted"] for r in rs) / len(rs) for rs in cells.values()]
    ys = [sum(r["saved"] for r in rs) / len(rs) for rs in cells.values()]
    ax.scatter(xs, ys, s=30, color=color, edgecolor="white", linewidth=0.8, label=label, zorder=3)
ax.plot([-3, 5], [-3, 5], color=MUTE, lw=1.2, ls=(0, (4, 3)), zorder=2)
ax.text(4.9, 2.6, "measured =\npredicted", color=MUTE, fontsize=10, ha="right", va="top", linespacing=1.1)
ax.axhline(0, color=GREY, lw=0.8)
ax.set_xlabel("predicted saving per run", fontsize=10.5)
ax.set_ylabel("measured saving per run", fontsize=10.5)
ax.tick_params(labelsize=10)
ax.legend(frameon=False, loc="upper left", fontsize=10, labelcolor=MUTE)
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
style = {"llm": (VIOLET, "Gemini guesser"), "rules": (INK, "Rules"), "mined": (SLATE, "Mined")}
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.8))
for name, rws in res.items():
    c, lab = style[name]
    live = [r for r in rws if r[1]]
    ax[0].plot([r[0] for r in live], [r[3] for r in live], marker="o", ms=4.5, lw=2.0, color=c, label=lab)
    ax[1].plot([r[2] for r in rws], [r[4] for r in rws], marker="o", ms=4.5, lw=2.0, color=c, label=lab)
ax[0].set(xlabel="confidence threshold", ylabel="precision", ylim=(0, 1.08))
ax[1].set(xlabel="wasted launches", ylabel="estimated seconds saved")
ax[0].legend(frameon=False, loc="center right", fontsize=10.5, labelcolor=MUTE)
for a in ax:
    a.xaxis.label.set_size(10.5)
    a.yaxis.label.set_size(10.5)
    a.tick_params(labelsize=10)
fig.tight_layout(w_pad=2.0)
save(fig, "threshold.png")

with open(os.path.join(OUT, "sizes.json"), "w") as f:
    json.dump(SIZES, f)
print("wrote charts to", OUT)
