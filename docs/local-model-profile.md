# Local model profile

## Recommended baseline: CPU-only, 16 GB RAM

| Role | Model | Purpose |
|---|---|---|
| Chat / agent reasoning | `qwen2.5:3b` | Local incident planning, diagnosis and resolution drafting |
| Embeddings | `nomic-embed-text` | Semantic retrieval over runbooks and incident knowledge |

This profile assumes no usable NVIDIA GPU. It is a practical starting point, not a performance guarantee. CPU generation will be slower than GPU inference, and Windows, Docker Desktop, Qdrant and other applications also consume memory.

## Windows 11 setup

Use Ollama natively on Windows for the simplest CPU-only setup. Install Ollama for Windows, then open PowerShell in the repository root:

```powershell
Copy-Item .env.example .env
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
docker compose up -d qdrant
docker compose up --build -d api frontend
```

The API container must reach Ollama on the Windows host. Set this in `.env`:

```dotenv
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

If running the API directly on Windows rather than in Docker, use `http://localhost:11434`.

## Resource guidance

- Keep only one chat model loaded at a time.
- Close memory-heavy applications while evaluating.
- If the system starts paging or inference is too slow, try `qwen2.5:1.5b` and compare quality against the same evaluation set.
- Avoid running local model training or fine-tuning on this workstation; this project uses inference and retrieval-augmented generation.
- Record model tag, Ollama version, CPU, RAM, time-to-first-token and end-to-end latency with each evaluation.

## Quality gates before upgrading

Compare candidate models on groundedness, correct source citations, JSON validity, incident task success, unsafe-action refusal, latency and peak memory. Choose the model that performs best on the evaluation set within the resource budget, not simply the largest model.
