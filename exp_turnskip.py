"""Experiment H: turn-skipping (prefetch the agent's next batch and show it the results early) on real tools.

Both modes use a real Gemini agent that answers parallel calls in one turn (experiment G):
  baseline - no speculation
  skip     - after each batch, a Flash-Lite guesser predicts the next batch; if confident (>= --min-conf),
             read-only and provenance-clean, it is run now and its results are shown with the current turn.

  python exp_turnskip.py --reps 3                                   # Flash-Lite agent (default)
  python exp_turnskip.py --reps 3 --agent-model gemini-pro-latest   # Pro agent (uses the daily Pro cap)

Not lossless: correctness is measured per run (expected tokens in the answer, no tool errors).
"""
import argparse
import csv
import json
import os
import random
import time

import real_tools
from agent import GeminiBrain, run_agent
from exp_real_tools import TASKS
from real_tools import REAL_TOOLS
from runtime import Runtime
from turnskip import BatchGuesser, SkipBrain, run_agent_skip


def correct(task, answer, history):
    """Same check as exp_real_tools.run_one: expected tokens in the answer and no tool error in any result."""
    return bool(answer) and all(t.lower() in answer.lower() for t in task.tokens) and not any(
        "error" in h["result"] for h in history)


def run_one(task, mode, agent_model, min_conf, guesser, style="calls"):
    real_tools.CALL_LOG.clear()
    rt = Runtime(REAL_TOOLS)
    if mode == "baseline":
        agent = GeminiBrain(REAL_TOOLS, model=agent_model, parallel=True)
        answer, secs, history = run_agent(task.prompt, agent, rt, verbose=False)
        stats = {}
    else:
        agent = SkipBrain(REAL_TOOLS, model=agent_model, style=style)
        answer, secs, history, stats = run_agent_skip(task.prompt, agent, rt, guesser, REAL_TOOLS, min_conf)
    rt.pool.shutdown(wait=True)
    rt.close()
    backoff = getattr(agent.llm, "backoff_s", 0.0) + (getattr(guesser.llm, "backoff_s", 0.0) if mode == "skip" else 0.0)
    real = [h for h in history if not h.get("injected")]
    return {"task": task.id, "mode": mode, "agent_model": agent.model, "seconds": round(secs - backoff, 3),
            "correct": correct(task, answer, history), "agent_turns": len(agent.raw_log),
            "agent_calls": len(real), "injected_calls": stats.get("injected_calls", 0),
            "injected_batches": stats.get("injected_batches", 0), "redundant_calls": stats.get("redundant_calls", 0),
            "held_back": stats.get("held_back", 0), "guess_s": stats.get("guess_s", 0.0),
            "answer": (answer or "")[:300],
            "history": json.dumps([[h["tool"], h["args"], bool(h.get("injected"))] for h in history])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--agent-model", default=None, help="default: Flash-Lite (the guesser's model)")
    ap.add_argument("--min-conf", type=float, default=0.95)
    ap.add_argument("--tasks", default=None, help="comma-separated task ids")
    ap.add_argument("--style", choices=["calls", "note"], default="calls",
                    help="show the prefetch as the agent's own calls (default) or as a text note")
    a = ap.parse_args()
    from llm_client import spec_model
    agent_model = a.agent_model or spec_model()
    guesser = BatchGuesser(REAL_TOOLS)
    print(f"agent model: {agent_model}  guesser model: {guesser.model}  min_conf: {a.min_conf}  style: {a.style}")
    tasks = [t for t in TASKS if not a.tasks or t.id in a.tasks.split(",")]
    rows = []
    for rep in range(a.reps):
        order = [(t, m) for t in tasks for m in ("baseline", "skip")]
        random.Random(rep).shuffle(order)
        for t, m in order:
            row = run_one(t, m, agent_model, a.min_conf, guesser, a.style)
            row["rep"] = rep
            rows.append(row)
            print(f"rep {rep} {t.id:<10} {m:<8} {row['seconds']:>6.2f}s correct={row['correct']} turns={row['agent_turns']}"
                  f" injected={row['injected_calls']} redundant={row['redundant_calls']}", flush=True)
    tag = "pro" if "pro" in agent_model else "flashlite"
    path = os.path.join("workspace", "results", time.strftime(f"turnskip_{tag}_{a.style}_%Y%m%d_%H%M%S.csv"))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {len(rows)} runs to {path}")


if __name__ == "__main__":
    main()
