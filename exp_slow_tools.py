"""Experiment I: a real Gemini agent on slower REAL tools (whole-article Wikipedia fetches), three stacked modes.

  baseline - parallel calls answered in one turn (experiment G), no speculation
  spec     - baseline + the Flash-Lite guesser starts the next call early (the original idea)
  skip     - baseline + turn-skipping (experiment H): prefetch the predicted next batch and show it to the agent early
             (not lossless, so correctness is measured)

  python exp_slow_tools.py --reps 1 --tasks slow_llm                   # pilot
  python exp_slow_tools.py --reps 3 --agent-model gemini-pro-latest    # the real run (uses the Pro daily cap)
"""
import argparse
import csv
import json
import os
import random
import time

import real_tools
from agent import GeminiBrain, run_agent
from runtime import Runtime
import slow_tools
from slow_tools import SLOW_TASKS, SLOW_TOOLS
from speculator import LLMSpeculator
from turnskip import BatchGuesser, SkipBrain, run_agent_skip


def correct(task, answer, history):
    return bool(answer) and all(t.lower() in answer.lower() for t in task.tokens) and not any(
        "error" in h["result"] for h in history)


def run_one(task, mode, agent_model, guesser, min_conf):
    real_tools.CALL_LOG.clear()
    slow_tools.RATE_LIMITED.clear()
    stats, backoff_extra = {}, 0.0
    if mode == "skip":
        rt = Runtime(SLOW_TOOLS)
        agent = SkipBrain(SLOW_TOOLS, model=agent_model)
        answer, secs, history, stats = run_agent_skip(task.prompt, agent, rt, guesser, SLOW_TOOLS, min_conf)
        backoff_extra = getattr(guesser.llm, "backoff_s", 0.0)
    else:
        spec = LLMSpeculator(SLOW_TOOLS) if mode == "spec" else None
        rt = Runtime(SLOW_TOOLS, speculator=spec)
        agent = GeminiBrain(SLOW_TOOLS, model=agent_model, parallel=True)
        answer, secs, history = run_agent(task.prompt, agent, rt, verbose=False)
        backoff_extra = getattr(getattr(spec, "llm", None), "backoff_s", 0.0)
    rt.pool.shutdown(wait=True)
    rt.close()
    s = rt.summary()
    backoff = getattr(agent.llm, "backoff_s", 0.0) + backoff_extra
    lat = [x[1] for x in real_tools.CALL_LOG if x[0] == "wiki_fetch_page"]
    return {"task": task.id, "mode": mode, "agent_model": agent.model, "seconds": round(secs - backoff, 3),
            "correct": correct(task, answer, history), "agent_turns": len(agent.raw_log),
            "calls": len([h for h in history if not h.get("injected")]), "injected_calls": stats.get("injected_calls", 0),
            "launched": s["speculative_calls"], "hits": s["hits"], "too_late": s["too_late"], "wasted": s["wasted"],
            "rate_limited": len(slow_tools.RATE_LIMITED), "fetch_mean_s": round(sum(lat) / len(lat), 2) if lat else None, "fetch_n": len(lat),
            "answer": (answer or "")[:300]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--agent-model", default=None, help="default: Flash-Lite; pass gemini-pro-latest for a Pro agent")
    ap.add_argument("--tasks", default=None, help="comma-separated task ids")
    ap.add_argument("--modes", default="baseline,spec,skip")
    ap.add_argument("--min-conf", type=float, default=0.95)
    a = ap.parse_args()
    from llm_client import spec_model
    agent_model = a.agent_model or spec_model()
    guesser = BatchGuesser(SLOW_TOOLS)
    print(f"agent model: {agent_model}  guesser model: {guesser.model}  min_conf: {a.min_conf}", flush=True)
    tasks = [t for t in SLOW_TASKS if not a.tasks or t.id in a.tasks.split(",")]
    rows = []
    for rep in range(a.reps):
        order = [(t, m) for t in tasks for m in a.modes.split(",")]
        random.Random(rep).shuffle(order)
        for t, m in order:
            row = run_one(t, m, agent_model, guesser, a.min_conf)
            row["rep"] = rep
            rows.append(row)
            print(f"rep {rep} {t.id:<19} {m:<8} {row['seconds']:>6.2f}s correct={row['correct']} turns={row['agent_turns']} "
                  f"hits={row['hits']}/{row['launched']} inj={row['injected_calls']} fetch~{row['fetch_mean_s']}s rl={row['rate_limited']}", flush=True)
    tag = "pro" if "pro" in agent_model else "flashlite"
    path = os.path.join("workspace", "results", time.strftime(f"slow_tools_{tag}_%Y%m%d_%H%M%S.csv"))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {len(rows)} runs to {path}")


if __name__ == "__main__":
    main()
