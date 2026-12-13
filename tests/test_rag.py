from pathlib import Path

import pytest

from rag import Retriever, ask, build_graph, load_chunks

CORPUS = Path(__file__).resolve().parents[1] / "corpus"


@pytest.fixture(scope="module")
def graph():
    return build_graph(Retriever(load_chunks(CORPUS)))


def test_answer_cites_real_chunks(graph):
    result = ask(graph, "How does the MCP server expose tools to a client?")
    assert result["sufficient"] is True
    assert result["citations"]
    assert any(citation.startswith("mcp#") for citation in result["citations"])
    assert result["answer"].endswith(".")


def test_irrelevant_question_refuses_to_guess(graph):
    result = ask(graph, "What is the capital of France?")
    assert result["sufficient"] is False
    assert result["answer"].startswith("Insufficient evidence")
    assert result["citations"] == []


def test_retrieval_loop_is_bounded(graph):
    result = ask(graph, "How do production agents redact private data and trace runs?")
    assert len(result["queries"]) <= 2
    assert result["sufficient"] is True


def test_every_citation_exists(graph):
    chunks = {chunk["id"] for chunk in load_chunks(CORPUS)}
    result = ask(graph, "How does the credit model handle missing income?")
    assert set(result["citations"]).issubset(chunks)
