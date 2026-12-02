"""Turn-skipping prototype: prefetch the agent's whole NEXT batch of calls and hand it the results early.

Plain speculation (runtime.py) only hides tool latency: the agent still spends one LLM turn asking for each
batch, and with a real agent a turn (~3.5 s with Pro) costs far more than a tool call (~0.4 s). Here, after the
agent's batch returns, a small guesser predicts the next batch. If every guessed call is read-only, confident
(>= min_conf) and passes the provenance rule, we run those calls now and append their results to the same
tool-result turn as a text note. If the agent would have asked for exactly those calls, it can skip that turn.

This is NOT lossless: the agent sees results it did not ask for, so its path and answer can change. Measure
correctness, never assume it. A call the agent still makes is served normally by the runtime (no reuse).
"""
import json
import re
import time

from agent import GeminiBrain

BATCH_PROMPT = """You predict the NEXT batch of tool calls an AI agent will make, given its task and the calls
it has made so far with their results. The agent may call several tools in one turn (in parallel).

Predict every call of the agent's next turn, with exact argument values (copy values from earlier results
when the agent will need them). If the agent will most likely answer now without calling a tool, return an
empty list. Give one confidence for the whole batch (probability that every call is exactly right).

Reply with ONLY JSON, no other text:
{"calls": [{"tool": "<name>", "args": {...}}, ...], "confidence": <0.0-1.0>}"""

NOTE = ("[Prefetched by the runtime: these read-only calls were already run for you; their results are below "
        "and are the same as calling the tools yourself. Do not call them again; use them if they are what you need.]")


class BatchGuesser:
    def __init__(self, tools, model=None):
        from llm_client import LLMClient, spec_model
        self.llm = LLMClient(model or spec_model())
        self.model = self.llm.model
        self.tool_desc = "\n".join(f"- {t.name}({', '.join(t.input_schema['properties'])}): {t.description}"
                                   for t in tools.values())

    def predict(self, task, history):
        hist = "\n".join(f"{i+1}. {h['tool']}({json.dumps(h['args'])}) -> {json.dumps(h['result'])}"
                         for i, h in enumerate(history))
        user = f"TASK: {task}\n\nTOOLS:\n{self.tool_desc}\n\nCALLS SO FAR:\n{hist}\n\nPredict the next batch."
        raw = self.llm.complete(BATCH_PROMPT, user, max_tokens=600)
        m = re.search(r"\{.*\}", raw, re.S)
        if not m:
            return [], 0.0
        try:
            d = json.loads(m.group(0))
        except json.JSONDecodeError:
            return [], 0.0
        calls = [c for c in d.get("calls") or [] if isinstance(c, dict) and c.get("tool")]
        return [{"tool": c["tool"], "args": c.get("args") or {}} for c in calls], float(d.get("confidence", 0))


class SkipBrain(GeminiBrain):
    """GeminiBrain (parallel) that can append a prefetch note to its next tool-result turn."""

    def __init__(self, tools, model=None, style="calls"):
        super().__init__(tools, model=model, parallel=True)
        assert style in ("calls", "note"), style
        self.style = style   # "calls": injected as the agent's own calls; "note": a text note with the results
        self.inject = None   # (guessed calls, their results, the real batch as (tool, result)) for the next turn

    def next_action(self, task, history):
        if self.inject and history:
            calls, results, real = self.inject
            self.inject = None
            self.contents.append(self.llm.tool_results_turn(real))   # answers to the calls the agent made
            if self.style == "calls":
                # show the prefetch as if the agent had made those calls itself: a model turn with the function
                # calls (placeholder thought signature, as Google documents for injected calls), then the results
                ty = self.llm.types
                self.contents.append(ty.Content(role="model", parts=[
                    ty.Part(function_call=ty.FunctionCall(name=c["tool"], args=c["args"]),
                            thought_signature=b"skip_thought_signature_validator") for c in calls]))
                self.contents.append(self.llm.tool_results_turn([(c["tool"], r) for c, r in zip(calls, results)]))
            else:
                body = "\n".join(f"{c['tool']}({json.dumps(c['args'])}) -> {json.dumps(r)}"
                                  for c, r in zip(calls, results))
                self.contents[-1].parts.append(self.llm.types.Part(text=NOTE + "\n" + body))
            t = time.perf_counter()
            content, action, raw = self.llm.step(self.contents, self.config, parallel=True)
            raw["llm_s"] = round(time.perf_counter() - t, 2)
            self.raw_log.append(raw)
            if content is not None:
                self.contents.append(content)
            if "calls" in action:
                self.last_batch = len(action["calls"])
            return action
        return super().next_action(task, history)


def provenance_ok(task, history, args):
    """Substring provenance: every string argument must already appear in the task or earlier results."""
    known = task + " " + json.dumps(history)
    return all(v in known for v in args.values() if isinstance(v, str))


def run_agent_skip(task, brain, runtime, guesser, tools, min_conf=0.95, max_steps=12):
    """Like agent.run_agent with parallel calls, plus prefetch-and-inject of the guessed next batch.

    Returns (answer, seconds, history, stats). history holds the agent's own calls and the injected ones
    (marked "injected": True), in the order the agent saw their results."""
    history, stats = [], {"guesses": 0, "injected_batches": 0, "injected_calls": 0, "held_back": 0,
                          "redundant_calls": 0, "guess_s": 0.0}
    injected = {}   # key -> prefetched result (read-only, from this run)
    t0 = time.perf_counter()
    action = {}
    for _ in range(max_steps):
        action = brain.next_action(task, history)
        if "final" in action:
            break
        calls = action["calls"] if "calls" in action else [action]
        keys = [json.dumps([c["tool"], c["args"]], sort_keys=True) for c in calls]
        fresh = [c for c, k in zip(calls, keys) if k not in injected]
        stats["redundant_calls"] += len(calls) - len(fresh)   # re-asked for a prefetched call: served from cache
        got = (runtime.call_many(fresh) if len(fresh) > 1 else
               [runtime.call(fresh[0]["tool"], fresh[0]["args"])] if fresh else [])
        got = iter(got)
        results = [injected[k] if k in injected else next(got) for k in keys]
        for c, r in zip(calls, results):
            history.append({"tool": c["tool"], "args": c["args"], "result": r})
        # guess the next batch from what the agent will see; this wait is on the critical path
        g = time.perf_counter()
        guess, conf = guesser.predict(task, history)
        stats["guess_s"] += time.perf_counter() - g
        stats["guesses"] += 1
        ok = (guess and conf >= min_conf
              and all(c["tool"] in tools and tools[c["tool"]].read_only for c in guess)
              and all(provenance_ok(task, history, c["args"]) for c in guess))
        if not ok:
            if guess:
                stats["held_back"] += 1
            continue
        try:
            pre = runtime.call_many(guess) if len(guess) > 1 else [runtime.call(guess[0]["tool"], guess[0]["args"])]
        except Exception:      # a malformed guess (bad args) must never break the agent
            stats["held_back"] += 1
            continue
        brain.inject = (guess, pre, [(c["tool"], r) for c, r in zip(calls, results)])
        for c, r in zip(guess, pre):
            history.append({"tool": c["tool"], "args": c["args"], "result": r, "injected": True})
            injected[json.dumps([c["tool"], c["args"]], sort_keys=True)] = r
        stats["injected_batches"] += 1
        stats["injected_calls"] += len(guess)
    stats["guess_s"] = round(stats["guess_s"], 2)
    return action.get("final"), time.perf_counter() - t0, history, stats
