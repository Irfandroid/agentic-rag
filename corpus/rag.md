# Agentic retrieval augmented generation

Traditional RAG always retrieves, even when the corpus has nothing useful. Agentic RAG adds a decision: retrieve, judge whether the evidence is good enough, and either answer or try a different query.

The retrieval graph plans keywords, searches a TF-IDF index, grades the best score against a threshold, and rewrites the query once if the evidence is weak. The loop is bounded, so an irrelevant question cannot spin forever.

Answers must cite chunk identifiers that exist in the corpus. If the score stays below the threshold after the rewrite, the graph returns an explicit insufficient-evidence message. It does not invent an answer.

Grading is a deterministic threshold in this project. A production system can replace the grader with a model, but the citation check and the loop limit should stay deterministic.

The corpus is six short documents about the lab itself. That makes the demo inspectable: a reader can open the cited file and verify the sentence.
