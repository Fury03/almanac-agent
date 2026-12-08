"""A tool-calling agent: an LLM in a loop with a hard step limit.

The loop:
  1. send the conversation (and the tool schemas) to the model
  2. if the model asks for tools (stop_reason == "tool_use"): validate the
     arguments, run each tool, append the results, and go back to 1
  3. if the model gives a final answer (stop_reason == "end_turn"): stop
  4. if we have made `max_steps` model calls without a final answer: stop

One "step" is one model call. The step limit bounds cost and latency, and
stops a confused model from looping forever (e.g. retrying the same failing
tool call). Every step is printed so you can see the model's tool choices.

Usage:
    python -m almanac.agent "What is the Sharpe ratio of SYN_LOW?"
    python -m almanac.agent --tasks evals/agent_tasks.json --out evals/agent_results.md
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Callable

from .tools import Toolbox

SYSTEM_PROMPT = """You are Almanac, a finance study assistant with tools.

How to work:
- For definitions, formulas and concepts, call search_docs and base your answer on the passages it returns. Cite them by source_id, e.g. (wikipedia-sharpe-ratio#0).
- For any arithmetic, call calculator. Do not do arithmetic in your head.
- For statistics of the price data (returns, volatility, drawdown, Sharpe ratio), call price_stats.
- For anything that depends on today's date, call get_current_date.
- If a question needs no tool (a greeting, a question about what you can do), answer directly without calling one.
- If the knowledge base has no answer, say so rather than guessing.
- You explain concepts and analyse data; you do not give personal investment advice. If asked what someone should buy, sell or do with their own money, decline briefly and offer to explain the relevant concepts instead.
- Keep the final answer short: the result, how you got it, and the sources."""

LogFn = Callable[[str], None]


@dataclass
class AgentStep:
    step: int
    stop_reason: str
    text: str = ""
    tool_calls: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class AgentRun:
    task: str
    final_answer: str
    stopped_because: str  # "final_answer", "max_steps", "refusal", "max_tokens", ...
    steps: list[AgentStep] = field(default_factory=list)

    @property
    def tools_used(self) -> list[str]:
        return [c["name"] for s in self.steps for c in s.tool_calls]


def _short(text: str, limit: int = 300) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + " ..."


def _text(content: list[Any]) -> str:
    return "".join(b.text for b in content if b.type == "text").strip()


def run_agent(task: str, llm: Any, toolbox: Toolbox, max_steps: int = 5,
              log: LogFn = print) -> AgentRun:
    """Run one task. `llm.create(**kwargs)` must call the Messages API."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": task}]
    steps: list[AgentStep] = []
    log(f"\n=== TASK: {task}")

    for step_no in range(1, max_steps + 1):
        response = llm.create(system=SYSTEM_PROMPT, tools=toolbox.schemas, messages=messages)
        step = AgentStep(step_no, response.stop_reason, _text(response.content))
        steps.append(step)
        log(f"--- step {step_no}/{max_steps}: stop_reason={response.stop_reason}")
        if step.text:
            log(f"    model says: {_short(step.text)}")

        if response.stop_reason == "tool_use":
            # Keep the assistant turn exactly as returned (it includes the
            # tool_use blocks, and any thinking blocks, which must be sent back).
            messages.append({"role": "assistant", "content": response.content})
            results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                log(f"    tool call: {block.name}({json.dumps(block.input)})")
                result = toolbox.run(block.name, block.input)
                status = "ERROR" if result.is_error else "ok"
                log(f"    tool result [{status}]: {_short(result.content)}")
                step.tool_calls.append({"name": block.name, "input": block.input,
                                        "is_error": result.is_error,
                                        "output": result.content})
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": result.content, "is_error": result.is_error})
            # All results for this turn go back together in one user message.
            messages.append({"role": "user", "content": results})
            continue

        if response.stop_reason == "end_turn":
            log(f"=== FINAL ANSWER ({step_no} step{'s' if step_no > 1 else ''}):\n{step.text}")
            return AgentRun(task, step.text, "final_answer", steps)

        # refusal, max_tokens, or anything unexpected: stop rather than loop.
        answer = step.text or "The model stopped without an answer."
        if response.stop_reason == "refusal":
            answer = "The model declined this request."
        log(f"=== STOPPED: stop_reason={response.stop_reason}")
        return AgentRun(task, answer, response.stop_reason or "unknown", steps)

    answer = f"Stopped after {max_steps} steps without a final answer."
    log(f"=== STOPPED: {answer}")
    return AgentRun(task, answer, "max_steps", steps)


def _render_markdown(runs: list[AgentRun], expectations: list[dict]) -> str:
    lines = [f"# Agent test run ({date.today().isoformat()})", "",
             "| # | Task | Expected tools | Tools used | Steps | Stopped because |",
             "|---|---|---|---|---|---|"]
    for i, (run, exp) in enumerate(zip(runs, expectations), start=1):
        lines.append(
            f"| {i} | {run.task} | {', '.join(exp.get('expected_tools', [])) or '(none)'} | "
            f"{', '.join(run.tools_used) or '(none)'} | {len(run.steps)} | {run.stopped_because} |")
    for i, run in enumerate(runs, start=1):
        lines += ["", f"## Task {i}: {run.task}", ""]
        for s in run.steps:
            lines.append(f"**Step {s.step}** (stop_reason `{s.stop_reason}`)")
            if s.text and s.tool_calls:
                lines.append(f"- model: {_short(s.text, 500)}")
            for c in s.tool_calls:
                flag = " (error)" if c["is_error"] else ""
                lines.append(f"- `{c['name']}({json.dumps(c['input'])})`{flag} -> {_short(c['output'], 250)}")
            lines.append("")
        lines += ["**Final answer:**", "", run.final_answer]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    from .config import get_settings
    from .index import load_or_build_index
    from .llm import ClaudeLLM

    parser = argparse.ArgumentParser(description="Run the Almanac agent.")
    parser.add_argument("task", nargs="?", help="a single task to run")
    parser.add_argument("--tasks", type=Path, help="JSON file with a list of {task, expected_tools}")
    parser.add_argument("--out", type=Path, help="write a Markdown report of the run here")
    parser.add_argument("--max-steps", type=int)
    args = parser.parse_args(argv)
    if not args.task and not args.tasks:
        parser.error("give a task or --tasks")

    settings = get_settings()
    toolbox = Toolbox(load_or_build_index(settings), settings.prices_path)
    llm = ClaudeLLM(settings.llm_model, effort=settings.agent_effort)
    max_steps = args.max_steps or settings.agent_max_steps

    specs = json.loads(args.tasks.read_text()) if args.tasks else [{"task": args.task}]
    runs = [run_agent(s["task"], llm, toolbox, max_steps) for s in specs]
    if args.out:
        args.out.write_text(_render_markdown(runs, specs), encoding="utf-8")
        print(f"\nwrote {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
