"""The agent loop plus two interchangeable 'brains':

  GeminiBrain    - real Gemini model via function calling (needs GEMINI_API_KEY)
  ScriptedBrain  - offline stand-in with a fixed plan and simulated thinking time,
                   used to test the pipeline and timing without an API key
"""
import json
import time


class ScriptedBrain:
    """Follows a fixed plan for the flight-comparison task. think_s mimics LLM latency."""
    name = "scripted"

    def __init__(self, think_s=1.5):
        self.think_s = think_s

    def next_action(self, task, history):
        time.sleep(self.think_s)
        if not history:
            return {"tool": "search_flights", "args": {"origin": "IAH", "dest": "DEN", "date": "2026-11-06"}}
        searches = [h for h in history if h["tool"] == "search_flights"]
        nonstop = [f["flight_id"] for f in searches[0]["result"]["flights"] if f["nonstop"]]
        done = [h["args"]["flight_id"] for h in history if h["tool"] == "get_fare_details"]
        for fid in nonstop:
            if fid not in done:
                return {"tool": "get_fare_details", "args": {"flight_id": fid}}
        fares = {h["args"]["flight_id"]: h["result"] for h in history if h["tool"] == "get_fare_details"}
        prices = {f["flight_id"]: f["price"] for f in searches[0]["result"]["flights"]}
        rows = [f"{fid}: ${prices[fid]} + ${fares[fid]['bag_fee_usd']} bag = ${prices[fid] + fares[fid]['bag_fee_usd']}"
                for fid in nonstop]
        return {"final": "Nonstop options with baggage: " + "; ".join(rows)}


class GeminiBrain:
    """Real Gemini model via function calling (needs GEMINI_API_KEY; model from GEMINI_MODEL)."""
    name = "gemini"

    def __init__(self, tools, model=None, parallel=False):
        from llm_client import LLMClient
        self.parallel = parallel   # run every call of a parallel function-call turn, answer them in one turn
        self.last_batch = 1        # how many calls the previous turn made (results to send back)
        self.llm = LLMClient(model)
        self.model = self.llm.model
        self.config = self.llm.tool_config(tools)
        self.contents = []
        self.raw_log = []     # one entry per model call: what the model actually returned, plus timing

    def next_action(self, task, history):
        # Build the conversation incrementally so the model's own turns (with their thought
        # signatures) are sent back unchanged, instead of being re-serialized from `history`.
        if not history:
            self.contents = [self.llm.user_turn(task)]
        elif self.parallel:
            self.contents.append(self.llm.tool_results_turn(
                [(h["tool"], h["result"]) for h in history[-self.last_batch:]]))
        else:
            h = history[-1]
            self.contents.append(self.llm.tool_result_turn(h["tool"], h["result"]))
        t = time.perf_counter()
        content, action, raw = self.llm.step(self.contents, self.config, parallel=self.parallel)
        if "calls" in action:
            self.last_batch = len(action["calls"])
        raw["llm_s"] = round(time.perf_counter() - t, 2)
        self.raw_log.append(raw)
        if content is not None:
            self.contents.append(content)
        return action


def run_agent(task, brain, runtime, max_steps=12, verbose=True):
    history = []
    t0 = time.perf_counter()
    for _ in range(max_steps):
        action = brain.next_action(task, history)   # speculation runs during this wait
        if "final" in action:
            break
        calls = action["calls"] if "calls" in action else [action]
        results = runtime.call_many(calls) if len(calls) > 1 else [runtime.call(calls[0]["tool"], calls[0]["args"])]
        for c, result in zip(calls, results):
            history.append({"tool": c["tool"], "args": c["args"], "result": result})
            if verbose:
                print(f"  [{time.perf_counter() - t0:5.1f}s] {c['tool']}({json.dumps(c['args'])})")
        runtime.observe(task, history)              # start guessing the NEXT call immediately
    return action.get("final"), time.perf_counter() - t0, history
