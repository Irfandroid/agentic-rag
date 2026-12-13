"""Agentic RAG: retrieve, grade, rewrite once, cite or refuse.

Run: python app.py  ->  http://127.0.0.1:8795
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import rag  # noqa: E402
import ui  # noqa: E402
import weblab  # noqa: E402

REPO = "https://github.com/Irfandroid/ai-lab-agentic-rag"


@lru_cache(maxsize=1)
def graph():
    retriever = rag.Retriever(rag.load_chunks(ROOT / "corpus"))
    return rag.build_graph(retriever)


def handler(values: dict) -> dict:
    question = values["question"].strip()
    if len(question) < 2:
        raise ValueError("Ask a question first.")
    result = rag.ask(graph(), question)
    citations = "".join(f'<span class="chip">{ui.esc(item)}</span>' for item in result["citations"])
    chunks = "".join(
        f'<div style="border-top:1px solid var(--line);padding-top:9px;margin-top:9px">'
        f'<b class="mono" style="display:flex;justify-content:space-between">{ui.esc(item["id"])}'
        f'<span>{item["score"]:.3f}</span></b>'
        f'<div class="meter" style="height:4px"><i style="width:{min(item["score"]*100,100):.0f}%"></i></div>'
        f'<span class="small">{ui.esc(item["text"][:280])}…</span></div>'
        for item in sorted(result["retrieved"], key=lambda x: -x["score"])[:3])
    html = f"""
      <p>{ui.badge("grounded" if result["sufficient"] else "insufficient evidence", "ok" if result["sufficient"] else "bad")}</p>
      <p style="margin:12px 0 0;font-size:16px">{ui.esc(result["answer"])}</p>
      <div class="chips" style="margin-top:12px">{citations}</div>
      <div style="margin-top:16px">{chunks}</div>"""
    return {"result": html,
            "note": f"Queries used: {len(result['queries'])}. The loop stops after two retrievals; a weak match returns a refusal, not a guess."}


app: FastAPI = weblab.build_app(
    number="05", level="Intermediate", title="Agentic RAG",
    summary="Retrieve, grade the evidence, rewrite the query once if it is weak, then answer with real chunk ids or refuse. The loop is bounded.",
    stack=["LangGraph", "TF-IDF", "citations"],
    repo=REPO,
    fields=[{"name": "question", "label": "Question", "type": "textarea", "rows": 3,
             "value": "How does the MCP server expose tools?",
             "placeholder": "Ask about the MCP server, credit model, or RAG loop"}],
    handler=handler,
    evidence=[("Corpus", "6 markdown docs"), ("Retriever", "TF-IDF cosine"), ("Loop", "max 2 retrievals"), ("Refusal", "below 0.12 score")],
    note="The corpus documents this lab. Citations are chunk ids a reader can open and check.",
    action="Retrieve and answer", port=8795,
)

if __name__ == "__main__":
    weblab.serve(app, 8795)
