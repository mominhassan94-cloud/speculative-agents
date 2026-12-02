"""Experiment C (offline, no API calls): is a guesser's confidence trustworthy, and what does a threshold buy? (H6)

Reads the committed live event logs. For every `guess` event it finds the next real call in the same run and marks
the guess correct if tool and arguments match exactly. Then it replays the runtime's gate offline: a guess is
launched if it is a read-only tool and its confidence is >= theta. For each theta it reports precision (hits /
launched), recall (hits / real read-only calls), wasted launches, and an estimated time saving
(hits x mean saved seconds per observed hit, so it is a proxy, not a re-run).

    .venv/bin/python exp_calibration.py            # prints tables and writes workspace/figures/h6_threshold.png
"""
import json
import os
from collections import defaultdict

import mock_tools

FILES = ["workspace/results/live_heldout_setup2_20261124.events.jsonl",
         "workspace/results/live_train_setup3_pro_20261124.events.jsonl"]
THETAS = [0.0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.01]
GUESSERS = {"llm": ("llm",), "rules": ("rules",), "mined": ("mined",)}   # llm+subs is the same guesser as llm


def load():
    runs = defaultdict(list)   # (file, mode, task, rep) -> ordered events
    for f in FILES:
        for line in open(f):
            e = json.loads(line)
            runs[(f, e["mode"], e["task"], e["rep"])].append(e)
    return runs


def same(a, b):
    return a["tool"] == b["tool"] and (a.get("args") or {}) == (b.get("args") or {})


def collect(runs, modes):
    """-> list of (conf, correct, read_only) guesses, n real read-only calls, saved seconds per observed hit."""
    guesses, real_ro, saved = [], 0, []
    for (f, mode, task, rep), ev in runs.items():
        if mode not in modes:
            continue
        for i, e in enumerate(ev):
            if e["kind"] == "real_call" and mock_tools.TOOLS[e["tool"]].read_only:
                real_ro += 1
                if e.get("hit"):
                    saved.append(e["saved_s"])
            if e["kind"] == "guess":
                nxt = next((x for x in ev[i + 1:] if x["kind"] == "real_call"), None)
                guesses.append((e["conf"], bool(nxt and same(e, nxt)), mock_tools.TOOLS[e["tool"]].read_only))
    return guesses, real_ro, (sum(saved) / len(saved) if saved else 0.0)


def main():
    runs = load()
    results = {}
    for name, modes in GUESSERS.items():
        guesses, real_ro, mean_saved = collect(runs, modes)
        ro = [g for g in guesses if g[2]]
        print(f"\n=== {name}: {len(guesses)} guesses ({len(ro)} read-only), {real_ro} real read-only calls, "
              f"mean saved per hit {mean_saved:.2f}s ===")
        bins = [(0.0, 0.5), (0.5, 0.7), (0.7, 0.85), (0.85, 0.95), (0.95, 1.01)]
        print("calibration (read-only guesses):  conf bin     n   exact-correct")
        for lo, hi in bins:
            b = [g for g in ro if lo <= g[0] < hi]
            if b:
                print(f"                                 [{lo:.2f},{min(hi, 1):.2f})  {len(b):>4}   {sum(g[1] for g in b) / len(b):.2f}")
        print(f"{'theta':>6}{'launched':>9}{'hits':>6}{'wasted':>7}{'precision':>10}{'recall':>8}{'est saved s':>12}")
        rows = []
        for th in THETAS:
            sel = [g for g in ro if g[0] >= th]
            hits = sum(g[1] for g in sel)
            prec = hits / len(sel) if sel else float("nan")
            rec = hits / real_ro if real_ro else 0
            rows.append((th, len(sel), hits, len(sel) - hits, prec, rec, hits * mean_saved))
            print(f"{th:>6.2f}{len(sel):>9}{hits:>6}{len(sel) - hits:>7}{prec:>10.2f}{rec:>8.2f}{hits * mean_saved:>12.1f}")
        results[name] = rows
    plot(results)


def plot(results):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    colors = {"llm": "#2a6fdb", "rules": "#d9822b", "mined": "#7a7a7a"}
    for name, rows in results.items():
        th = [r[0] for r in rows if r[1]]
        ax[0].plot(th, [r[4] for r in rows if r[1]], marker="o", label=name, color=colors[name])
        ax[1].plot([r[3] for r in rows], [r[6] for r in rows], marker="o", label=name, color=colors[name])
    ax[0].set(xlabel="confidence threshold", ylabel="precision (hits / launched)", ylim=(0, 1.05),
              title="Precision vs threshold")
    ax[1].set(xlabel="wasted launches", ylabel="estimated seconds saved", title="Saved time vs waste")
    ax[0].legend(frameon=False)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    os.makedirs("workspace/figures", exist_ok=True)
    fig.tight_layout()
    fig.savefig("workspace/figures/h6_threshold.png", dpi=150)
    print("\nwrote workspace/figures/h6_threshold.png")


if __name__ == "__main__":
    main()
