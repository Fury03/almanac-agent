import numpy as np

from almanac.index import VectorIndex
from almanac.rag import IDK, SYSTEM_PROMPT, answer_question, cited_numbers, is_idk

from conftest import FakeLLM, make_chunk


def test_search_ranks_by_cosine():
    emb = np.array([[1, 0], [0.6, 0.8], [0, 1]], dtype=np.float32)
    index = VectorIndex(emb, [make_chunk(f"d{i}", "x") for i in range(3)])
    hits = index.search(np.array([1.0, 0.1]), k=2)
    assert [h.chunk.doc_id for h in hits] == ["d0", "d1"]
    assert hits[0].score > hits[1].score


def test_save_and_load(tmp_path, retriever):
    retriever.index.save(tmp_path)
    loaded = VectorIndex.load(tmp_path)
    assert np.allclose(loaded.embeddings, retriever.index.embeddings)
    assert loaded.chunks == retriever.index.chunks


def test_retrieves_right_chunk(retriever):
    assert retriever.retrieve("what does beta measure", 1)[0].chunk.doc_id == "beta"


def test_answer_question_sends_top_k_context(retriever):
    llm = FakeLLM()
    result = answer_question("what is the sharpe ratio", retriever, llm, k=3)
    system, user = llm.calls[0]
    assert system == SYSTEM_PROMPT and "I don't know" in system
    assert "[1]" in user and "[3]" in user and "Question: what is the sharpe ratio" in user
    assert result.sources[0]["doc_id"] == "sharpe"
    assert result.sources[0]["cited"] is True
    assert len(result.sources) == 3


def test_idk_and_citations():
    assert is_idk(IDK) and is_idk("I don't know.") and not is_idk("The answer is 3.")
    assert cited_numbers("A [1] and B [2][3]") == {1, 2, 3}
