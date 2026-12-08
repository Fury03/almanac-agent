"""FastAPI service.

    uvicorn almanac.api:app --reload
    curl -X POST localhost:8000/ask -H 'content-type: application/json' \
         -d '{"question": "What does the Sharpe ratio measure?"}'

The Anthropic API key is read from the ANTHROPIC_API_KEY environment variable.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from .agent import run_agent
from .config import Settings, get_settings
from .rag import answer_question
from .tools import Toolbox


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000,
                          examples=["What does the Sharpe ratio measure?"])


class Source(BaseModel):
    rank: int
    doc_id: str
    chunk_id: str
    title: str
    source: str
    score: float = Field(description="cosine similarity between question and chunk")
    cited: bool = Field(description="whether the answer cites this passage")
    private: bool = Field(description="from the private, non-redistributable folder")
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


class AgentRequest(BaseModel):
    task: str = Field(min_length=3, max_length=2000)


class AgentResponse(BaseModel):
    answer: str
    stopped_because: str
    tools_used: list[str]
    steps: int


def create_app(settings: Settings | None = None, retriever: Any = None, llm: Any = None,
               agent_llm: Any = None) -> FastAPI:
    """Factory so tests can inject a fake retriever and LLM."""
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        from .index import load_or_build_index

        app.state.retriever = retriever or load_or_build_index(settings)
        app.state.llm = llm
        app.state.agent_llm = agent_llm
        yield

    app = FastAPI(title="Almanac", lifespan=lifespan,
                  description="Answers finance questions from a curated knowledge base "
                              "and analyses price data.")

    def get_llm(request: Request, attr: str, effort: str) -> Any:
        if getattr(request.app.state, attr) is None:
            from .llm import ClaudeLLM, MissingAPIKey

            try:
                setattr(request.app.state, attr, ClaudeLLM(settings.llm_model, effort=effort))
            except MissingAPIKey as exc:
                raise HTTPException(503, str(exc)) from exc
        return getattr(request.app.state, attr)

    @app.get("/health")
    def health(request: Request) -> dict:
        return {"status": "ok", "chunks": len(request.app.state.retriever.index)}

    @app.post("/ask", response_model=AskResponse)
    def ask(body: AskRequest, request: Request) -> AskResponse:
        result = answer_question(body.question, request.app.state.retriever,
                                 get_llm(request, "llm", settings.rag_effort), settings.top_k)
        return AskResponse(answer=result.answer, sources=[Source(**s) for s in result.sources])

    @app.post("/agent", response_model=AgentResponse)
    def agent(body: AgentRequest, request: Request) -> AgentResponse:
        toolbox = Toolbox(request.app.state.retriever, settings.prices_path)
        run = run_agent(body.task, get_llm(request, "agent_llm", settings.agent_effort),
                        toolbox, settings.agent_max_steps)
        return AgentResponse(answer=run.final_answer, stopped_because=run.stopped_because,
                             tools_used=run.tools_used, steps=len(run.steps))

    return app


app = create_app()
