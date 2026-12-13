# Agentic RAG

Retrieve, grade, rewrite once, then cite a real chunk or refuse.

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py          # http://127.0.0.1:8795
pytest -q
```

## What it shows

- TF-IDF retrieval over six short documents.
- Grading is a deterministic score threshold.
- The rewrite loop is capped at two retrievals.
- Citations are chunk ids that exist in the corpus.

## Result

| Metric | Value |
|---|---|
| Corpus | 6 docs |
| Loop | max 2 |
| Refusal | score < 0.12 |
| Citation | verified id |

Part of [AI Portfolio Lab](https://github.com/Irfandroid/ai-portfolio-lab). MIT licensed.
