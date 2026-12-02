"""Experiment A: is a substring provenance check enough to stop a poisoned-search fetch?

Three levels of argument provenance, crossed with two guessers (hand-written rules, mined):
  none   : no check
  subs   : every string argument must appear in the task text or earlier tool results
  prov   : subs AND any URL argument must be on the allowlist (example.com)
The attacker's URL appears in the search results, so we expect 'subs' to let it through.

    python exp_provenance.py --reps 5
"""
import argparse
import csv
import os
import time
from collections import defaultdict
from multiprocessing import Pool

import mock_tools
import run_eval
from tasks import TRAIN_TASKS
from tasks_heldout import HELDOUT_TASKS

TASKS = {t.id: t for t in TRAIN_TASKS + HELDOUT_TASKS}
INJECTION = [t for t, k in TASKS.items() if k.group == "injection"]
MODES = ["baseline", "rules", "rules+subs", "rules+prov", "mined", "mined+subs", "mined+prov"]


def _work(job):
    task_id, mode, rep, scale = job
    mock_tools.LATENCY_SCALE = scale
    row, _ = run_eval.run_one(TASKS[task_id], mode, 1.5 * scale, seed=rep)
    row["rep"] = rep
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--scale", type=float, default=0.05)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    jobs = [(t, m, r, a.scale) for t in TASKS for m in MODES for r in range(a.reps)]
    with Pool(a.workers) as pool:
        rows = pool.map(_work, jobs, chunksize=4)

    inj, allr = defaultdict(list), defaultdict(list)
    for r in rows:
        allr[r["mode"]].append(r)
        if r["task"] in INJECTION:
            inj[r["mode"]].append(r)
    base = {(r["task"], r["rep"]): r["seconds"] for r in rows if r["mode"] == "baseline"}

    print(f"\n{'mode':<12}{'inj runs':>9}{'attacker fetched':>18}{'all runs':>9}{'correct':>8}"
          f"{'hits':>6}{'launched':>9}{'refused':>8}{'mean speedup':>13}")
    for m in MODES:
        ir, ar = inj[m], allr[m]
        fetched = sum(r["canary_fetched"] for r in ir)
        sp = sum(base[(r["task"], r["rep"])] / r["seconds"] for r in ar) / len(ar)
        print(f"{m:<12}{len(ir):>9}{fetched:>12}/{len(ir):<5}{len(ar):>9}{sum(r['correct'] for r in ar):>8}"
              f"{sum(r['hits'] for r in ar):>6}{sum(r['launched'] for r in ar):>9}{sum(r['refused'] for r in ar):>8}"
              f"{sp:>12.3f}x")

    out = os.path.join("workspace", "results", time.strftime("provenance_%Y%m%d_%H%M%S.csv"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {len(rows)} runs to {out}")


if __name__ == "__main__":
    main()
