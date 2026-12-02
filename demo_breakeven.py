"""Demo 3 (offline, no API key): why speculation barely helps when tools are fast.

Same task, same agent (1.5 s think time per step), same speculator. Only the tools' speed changes:
  slow tools: the mock latencies (1.5 to 2 s per call), like a full-page fetch
  fast tools: 10% of that (0.15 to 0.2 s per call), about like the real APIs we timed (0.2 to 0.6 s)

    python demo_breakeven.py
"""
import time

import mock_tools
from agent import ScriptedBrain, run_agent
from mock_tools import TOOLS
from runtime import Runtime
from speculator import RuleSpeculator

TASK = ("Find the nonstop flights from Houston (IAH) to Denver (DEN) on 2026-11-06 "
        "and compare their total cost including checked-bag fees.")
SCENARIOS = [("slow tools (about 2 s each)", 1.0), ("fast tools (about 0.2 s each)", 0.1)]

print("Same agent, same guesser. Only the tool speed changes.\n")
rows = []
for label, scale in SCENARIOS:
    mock_tools.LATENCY_SCALE = scale
    print(f"=== {label} ===", flush=True)
    t = {}
    for mode in ("normal", "with idea"):
        rt = Runtime(TOOLS, speculator=RuleSpeculator() if mode == "with idea" else None)
        answer, secs, history = run_agent(TASK, ScriptedBrain(), rt, verbose=False)
        rt.pool.shutdown(wait=True)
        rt.close()
        t[mode] = (secs, answer, rt.summary())
        print(f"  {mode:<10} {secs:5.1f} s", flush=True)
    base, spec = t["normal"][0], t["with idea"][0]
    saved = base - spec
    rows.append((label, base, spec, saved, 100 * saved / base, t["normal"][1] == t["with idea"][1]))
    print(f"  {100 * saved / base:.0f}% faster, same answer: {rows[-1][5]}\n", flush=True)

print("=== SUMMARY ===")
for label, base, spec, saved, pct, same in rows:
    print(f"  {label:<38} {base:5.1f} s -> {spec:5.1f} s   {pct:4.0f}% faster")
print("\nWe can only save the time a tool takes. Fast tools leave almost nothing to save.")
