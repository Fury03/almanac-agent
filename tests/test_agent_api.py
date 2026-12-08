from datetime import date
from types import SimpleNamespace as NS

from fastapi.testclient import TestClient

from almanac.agent import run_agent
from almanac.api import create_app
from almanac.config import Settings
from almanac.tools import Toolbox

from conftest import FakeLLM
from test_tools import ROOT_PRICES


def text(t):
    return NS(type="text", text=t)


def tool_use(i, name, inp):
    return NS(type="tool_use", id=f"tu_{i}", name=name, input=inp)


class ScriptedLLM:
    """Plays back a fixed list of responses, one per model call."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


def test_agent_runs_tools_then_answers(retriever):
    llm = ScriptedLLM([
        NS(stop_reason="tool_use", content=[text("Let me compute."),
                                            tool_use(1, "calculator", {"expression": "(0.12-0.03)/0.18"})]),
        NS(stop_reason="end_turn", content=[text("The Sharpe ratio is 0.5.")]),
    ])
    run = run_agent("sharpe?", llm, Toolbox(retriever, ROOT_PRICES), max_steps=5, log=lambda s: None)
    assert run.stopped_because == "final_answer"
    assert run.final_answer == "The Sharpe ratio is 0.5."
    assert run.tools_used == ["calculator"]
    # second call carries the assistant tool_use turn and the tool_result
    second = llm.calls[1]["messages"]
    assert second[1]["role"] == "assistant"
    result = second[2]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "tu_1"
    assert '"result": 0.5' in result["content"]


def test_agent_reports_invalid_args_to_model(retriever):
    llm = ScriptedLLM([
        NS(stop_reason="tool_use", content=[tool_use(1, "search_docs", {"query": "beta", "top_k": 99})]),
        NS(stop_reason="end_turn", content=[text("ok")]),
    ])
    run = run_agent("q", llm, Toolbox(retriever, ROOT_PRICES), log=lambda s: None)
    result = llm.calls[1]["messages"][2]["content"][0]
    assert result["is_error"] is True and "top_k" in result["content"]
    assert run.steps[0].tool_calls[0]["is_error"]


def test_agent_stops_at_max_steps(retriever):
    looping = [NS(stop_reason="tool_use",
                  content=[tool_use(i, "get_current_date", {})]) for i in range(10)]
    llm = ScriptedLLM(looping)
    run = run_agent("q", llm, Toolbox(retriever, ROOT_PRICES, today=lambda: date(2026, 1, 1)),
                    max_steps=3, log=lambda s: None)
    assert run.stopped_because == "max_steps"
    assert len(llm.calls) == 3


def test_agent_answers_without_tools(retriever):
    llm = ScriptedLLM([NS(stop_reason="end_turn", content=[text("I can't give personal advice.")])])
    run = run_agent("what should I buy?", llm, Toolbox(retriever, ROOT_PRICES), log=lambda s: None)
    assert run.tools_used == [] and len(run.steps) == 1


def test_ask_endpoint(retriever, tmp_path):
    app = create_app(Settings(index_dir=tmp_path), retriever=retriever, llm=FakeLLM())
    with TestClient(app) as client:
        assert client.get("/health").json()["chunks"] == 4
        r = client.post("/ask", json={"question": "what is the sharpe ratio"})
        assert r.status_code == 200
        body = r.json()
        assert body["answer"].startswith("It is excess return")
        assert len(body["sources"]) == 3 and body["sources"][0]["doc_id"] == "sharpe"
        assert client.post("/ask", json={"question": ""}).status_code == 422


def test_missing_api_key_gives_503(retriever, tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    app = create_app(Settings(index_dir=tmp_path), retriever=retriever)
    with TestClient(app) as client:
        r = client.post("/ask", json={"question": "what is beta"})
        assert r.status_code == 503 and "ANTHROPIC_API_KEY" in r.json()["detail"]
