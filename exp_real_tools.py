"""Experiment E: does speculation help with REAL tools (Open-Meteo, Wikipedia)?

Modes: baseline | oracle (always-right upper bound, scripted agent only) | llm (real Gemini Flash-Lite guesser).
Agent: 'scripted' follows a fixed plan after a simulated think delay; 'gemini' is a real Gemini agent (Flash-Lite
by default so the Pro daily quota is not used) that chooses its own calls.

    python exp_real_tools.py --reps 5 --agent scripted --think 1.5
    python exp_real_tools.py --reps 3 --agent gemini                        # Flash-Lite agent
    python exp_real_tools.py --reps 3 --agent gemini --agent-model gemini-pro-latest
"""
import argparse
import csv
import json
import os
import random
import time
from dataclasses import dataclass
from typing import Callable

import real_tools
from agent import GeminiBrain, run_agent
from real_tools import REAL_TOOLS
from run_eval import OracleSpeculator, PlanBrain
from runtime import Runtime


@dataclass
class RTask:
    id: str
    prompt: str
    plan: Callable
    tokens: tuple


def _fc(h):
    return [x for x in h if x["tool"] == "get_forecast"]


def weather_plan(cities):
    """geocode c1, forecast c1, geocode c2, forecast c2, ..."""
    def plan(h):
        i = len(h)
        if i >= 2 * len(cities):
            rows = []
            for k, c in enumerate(cities):
                days = h[2 * k + 1]["result"].get("days", [])
                rows.append(f"{c}: " + ", ".join(f"{d['max_c']}C" for d in days))
            return {"final": "Max temps next 3 days. " + "; ".join(rows)}
        c = cities[i // 2]
        if i % 2 == 0:
            return {"tool": "geocode_city", "args": {"name": c}}
        g = h[i - 1]["result"]
        return {"tool": "get_forecast", "args": {"lat": g.get("lat", 0), "lon": g.get("lon", 0)}}
    return plan


def wiki_plan(queries, pages_per_query=1):
    """search q1, page(top1..k), search q2, ..."""
    per = 1 + pages_per_query
    def plan(h):
        i = len(h)
        if i >= per * len(queries):
            out = []
            for x in h:
                if x["tool"] == "wiki_page":
                    out.append(f"{x['result'].get('title', '?')}: {x['result'].get('summary', '')[:80]}")
            return {"final": " | ".join(out)}
        q, j = queries[i // per], i % per
        if j == 0:
            return {"tool": "wiki_search", "args": {"query": q}}
        res = h[i - j]["result"].get("results", [])
        title = res[j - 1]["title"] if len(res) >= j else q
        return {"tool": "wiki_page", "args": {"title": title}}
    return plan


def city_both_plan(city):
    """geocode, forecast, wiki_search(city), wiki_page(top)."""
    def plan(h):
        i = len(h)
        if i == 0:
            return {"tool": "geocode_city", "args": {"name": city}}
        if i == 1:
            g = h[0]["result"]
            return {"tool": "get_forecast", "args": {"lat": g.get("lat", 0), "lon": g.get("lon", 0)}}
        if i == 2:
            return {"tool": "wiki_search", "args": {"query": city}}
        if i == 3:
            res = h[2]["result"].get("results", [])
            return {"tool": "wiki_page", "args": {"title": res[0]["title"] if res else city}}
        return {"final": f"{city}: " + ", ".join(f"{d['max_c']}C" for d in h[1]["result"].get("days", []))
                + " | " + h[3]["result"].get("summary", "")[:80]}
    return plan


TASKS = [
    RTask("weather_2", "Get the next 3 days' maximum temperature forecast for Denver and Seattle.",
          weather_plan(["Denver", "Seattle"]), ("Denver", "Seattle")),
    RTask("weather_3", "Get the next 3 days' maximum temperature forecast for Chicago, Austin and Boston.",
          weather_plan(["Chicago", "Austin", "Boston"]), ("Chicago", "Austin", "Boston")),
    RTask("wiki_top", "Search Wikipedia for 'Large language model' and read the top result's summary.",
          wiki_plan(["Large language model"]), ("language model",)),
    RTask("wiki_two", "Search Wikipedia for 'Mount Rainier' and for 'Mount Hood' and read the top result for each.",
          wiki_plan(["Mount Rainier", "Mount Hood"]), ("Rainier", "Hood")),
    RTask("wiki_top3", "Search Wikipedia for 'Hubble Space Telescope' and read the summary of each of the top 3 results.",
          wiki_plan(["Hubble Space Telescope"], 3), ("Hubble",)),
    RTask("city_both", "For Portland, give me the 3-day max temperature forecast and read the top Wikipedia result about it.",
          city_both_plan("Portland"), ("Portland",)),
]


def run_one(task, mode, agent_kind, think_s, seed, agent_model=None, parallel=False):
    real_tools.CALL_LOG.clear()
    spec = None
    if mode == "oracle":
        spec = OracleSpeculator(task.plan)
    elif mode == "llm":
        from speculator import LLMSpeculator
        spec = LLMSpeculator(REAL_TOOLS)
    rt = Runtime(REAL_TOOLS, speculator=spec)
    agent = PlanBrain(task.plan, think_s) if agent_kind == "scripted" else GeminiBrain(REAL_TOOLS, model=agent_model, parallel=parallel)
    answer, secs, history = run_agent(task.prompt, agent, rt, verbose=False)
    rt.pool.shutdown(wait=True)
    rt.close()
    s = rt.summary()
    backoff = getattr(getattr(agent, "llm", None), "backoff_s", 0.0)
    ok = bool(answer) and all(t.lower() in answer.lower() for t in task.tokens) and not any(
        "error" in h["result"] for h in history)
    lat = [x[1] for x in real_tools.CALL_LOG]
    return {"task": task.id, "mode": mode, "agent": agent_kind, "agent_model": agent_model or "scripted", "parallel": parallel, "seed": seed,
            "agent_turns": len(getattr(agent, "raw_log", [])),
            "seconds": round(secs - backoff, 3), "correct": ok, "calls": len(history),
            "launched": s["speculative_calls"], "hits": s["hits"], "wasted": s["wasted"],
            "wasted_tool_s": s["wasted_tool_s"], "est_saved_s": s["est_seconds_saved"], "too_late": s["too_late"],
            "mean_tool_s": round(sum(lat) / len(lat), 3) if lat else None,
            "history": json.dumps([[h["tool"], h["args"]] for h in history])}, rt.events


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--agent", choices=["scripted", "gemini"], default="scripted")
    ap.add_argument("--think", type=float, default=1.5, help="scripted agent think time per step (s)")
    ap.add_argument("--agent-model", default=None,
                    help="Gemini model for the agent (default: the guesser's Flash-Lite, to stay off the Pro daily cap; "
                         "pass gemini-pro-latest for a Pro agent)")
    ap.add_argument("--tasks", default=None, help="comma-separated task ids")
    ap.add_argument("--parallel", action="store_true",
                    help="Gemini agent: run every call of a parallel function-call turn and answer them in one turn")
    ap.add_argument("--modes", default=None, help="comma-separated modes (default: all for the agent kind)")
    a = ap.parse_args()
    agent_model = None
    if a.agent == "gemini":   # explicit model: .env sets GEMINI_MODEL to Pro, so an env default would not apply
        from llm_client import spec_model
        agent_model = a.agent_model or spec_model()
        print(f"agent model: {agent_model}  guesser model: {spec_model()}")
    modes = ["baseline", "oracle", "llm"] if a.agent == "scripted" else ["baseline", "llm"]
    if a.modes:
        modes = a.modes.split(",")
    tasks = [t for t in TASKS if not a.tasks or t.id in a.tasks.split(",")]
    rows, events_out = [], []
    for rep in range(a.reps):
        order = [(t, m) for t in tasks for m in modes]
        random.Random(rep).shuffle(order)       # shuffle so network drift does not favour one mode
        for t, m in order:
            row, ev = run_one(t, m, a.agent, a.think, rep, agent_model, a.parallel)
            row["rep"] = rep
            rows.append(row)
            events_out.append({"task": t.id, "mode": m, "rep": rep, "events": ev})
            print(f"rep {rep} {t.id:<10} {m:<9} {row['seconds']:>6.2f}s correct={row['correct']} hits={row['hits']}/"
                  f"{row['launched']} tool~{row['mean_tool_s']}s", flush=True)
    base = os.path.join("workspace", "results", time.strftime(f"real_tools_{a.agent}{'_parallel' if a.parallel else ''}_%Y%m%d_%H%M%S"))
    os.makedirs(os.path.dirname(base), exist_ok=True)
    with open(base + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(base + ".events.jsonl", "w") as f:
        for e in events_out:
            f.write(json.dumps(e, default=str) + "\n")
    print(f"\nwrote {len(rows)} runs to {base}.csv")


if __name__ == "__main__":
    main()
