# Model-powered RAG design

The model gateway uses Ollama chat inference for planning, evidence synthesis and recommendations. The embedding model converts runbook chunks and incident queries into vectors. Model or retrieval outages fail visibly; the application does not silently substitute deterministic reasoning.

## Retrieval pipeline
1. Upload PDF, Markdown or TXT runbooks.
2. Extract page-aware text where available.
3. Normalize and chunk text with overlap.
4. Generate embeddings with the configured Ollama embedding model.
5. Upsert vectors and metadata into Qdrant.
6. Embed the incident query and retrieve top-k passages by cosine similarity.
7. Apply a configurable similarity threshold.
8. Supply passages to the Diagnostic Agent, which separates observations from hypotheses and cites source names/pages.

## Hardening roadmap
Current retrieval is dense vector search with a score threshold. A production-grade iteration should add hybrid lexical+dense retrieval, cross-encoder reranking, document versioning/deletion, tenant-scoped filters, malware scanning, source trust labels, prompt-injection screening, and retrieval evaluation (Recall@k, MRR, nDCG).
