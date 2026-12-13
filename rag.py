"""Agentic RAG: retrieve, grade, rewrite once, then answer or refuse.

The generator and grader are deterministic functions by design. Swap them for a
model without changing the graph or the citation contract.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TypedDict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOP = set("the a an of to in on for and or is are was were be with how what why does do "
           "it this that from as at by into than then".split())


def load_chunks(corpus: Path) -> list[dict]:
    chunks = []
    for path in sorted(corpus.glob("*.md")):
        for index, paragraph in enumerate(path.read_text(encoding="utf-8").split("\n\n")):
            text = paragraph.strip()
            if len(text) >= 80:
                chunks.append({"id": f"{path.stem}#{index}", "doc": path.stem, "text": text})
    return chunks


class Retriever:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform([chunk["text"] for chunk in chunks])

    def search(self, query: str, k: int = 3) -> list[dict]:
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        order = scores.argsort()[::-1][:k]
        return [{**self.chunks[i], "score": round(float(scores[i]), 4)}
                for i in order if scores[i] > 0]


class State(TypedDict, total=False):
    question: str
    queries: list[str]
    retrieved: list[dict]
    sufficient: bool
    answer: str
    citations: list[str]


def keywords(text: str) -> str:
    words = [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP]
    return " ".join(words)


def make_nodes(retriever: Retriever, threshold: float = 0.12):
    def plan(state: State) -> dict:
        return {"queries": [keywords(state["question"])]}

    def retrieve(state: State) -> dict:
        query = state["queries"][-1]
        found = retriever.search(query, k=3)
        merged = {item["id"]: item for item in [*state.get("retrieved", []), *found]}
        return {"retrieved": list(merged.values())}

    def grade(state: State) -> dict:
        best = max((item["score"] for item in state["retrieved"]), default=0.0)
        return {"sufficient": best >= threshold}

    def rewrite(state: State) -> dict:
        harder = f"{state['question']} {state['queries'][0]}"
        return {"queries": [*state["queries"], keywords(harder)]}

    def answer(state: State) -> dict:
        if not state["sufficient"]:
            return {"answer": "Insufficient evidence in the corpus. I will not guess.",
                    "citations": []}
        top = sorted(state["retrieved"], key=lambda item: -item["score"])[:2]
        body = " ".join(item["text"].split(".")[0].strip() + "." for item in top)
        return {"answer": body, "citations": [item["id"] for item in top]}

    return plan, retrieve, grade, rewrite, answer


def build_graph(retriever: Retriever, threshold: float = 0.12):
    from langgraph.graph import END, START, StateGraph

    plan, retrieve, grade, rewrite, answer = make_nodes(retriever, threshold)
    graph = StateGraph(State)
    graph.add_node("plan", plan)
    graph.add_node("retrieve", retrieve)
    graph.add_node("grade", grade)
    graph.add_node("rewrite", rewrite)
    graph.add_node("answer", answer)
    graph.add_edge(START, "plan")
    graph.add_edge("plan", "retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", lambda s: "answer" if s["sufficient"] or len(s["queries"]) >= 2
                                else "rewrite", {"rewrite": "rewrite", "answer": "answer"})
    graph.add_edge("rewrite", "retrieve")
    graph.add_edge("answer", END)
    return graph.compile()


def ask(graph, question: str) -> dict:
    return graph.invoke({"question": question})
