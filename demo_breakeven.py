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
SCENARIOS = [("slow tools (1.5 to 2 s per call)", 1.0), ("fast tools (0.15 to 0.2 s per call)", 0.1)]

print("Same agent, same guesser. Only the tool speed changes.\n")
rows = []
for label, scale in SCENARIOS:
    mock_tools.LATENCY_SCALE = scale
    print(f"=== {label} ===", flush=True)
    t = {}
    for mode in ("baseline", "speculative"):
        rt = Runtime(TOOLS, speculator=RuleSpeculator() if mode == "speculative" else None)
        answer, secs, history = run_agent(TASK, ScriptedBrain(), rt, verbose=False)
        rt.pool.shutdown(wait=True)
        rt.close()
        t[mode] = (secs, answer, rt.summary())
        print(f"  {mode:<12} {secs:5.1f} s", flush=True)
    base, spec = t["baseline"][0], t["speculative"][0]
    saved = base - spec
    rows.append((label, base, spec, saved, 100 * saved / base, t["baseline"][1] == t["speculative"][1]))
    print(f"  saved {saved:.1f} s  ({100 * saved / base:.0f}% faster), same answer: {rows[-1][5]}\n", flush=True)

print("=== SUMMARY ===")
for label, base, spec, saved, pct, same in rows:
    print(f"  {label:<38} {base:5.1f} s -> {spec:5.1f} s   {pct:4.0f}% faster")
print("\nA hit can only hide the tool's own time, so fast tools leave little to hide.")
