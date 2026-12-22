"""Ollama-backed model gateway. No deterministic fallback is used silently."""
import asyncio
import httpx
from app.config import settings

class ModelUnavailable(RuntimeError):
    pass

class OllamaGateway:
    def __init__(self):
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.timeout = settings.llm_timeout_seconds

    async def chat(self, system: str, user: str, temperature: float = 0.1) -> str:
        payload = {"model": settings.ollama_chat_model, "stream": False,
                   "messages": [{"role":"system","content":system},{"role":"user","content":user}],
                   "options": {"temperature": temperature}}
        last_error = None
        for attempt in range(settings.llm_max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(f"{self.base_url}/api/chat", json=payload)
                    response.raise_for_status()
                    return response.json()["message"]["content"]
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                last_error = exc
                if attempt < settings.llm_max_retries:
                    await asyncio.sleep(0.5 * (2 ** attempt))
        raise ModelUnavailable(f"Local model request failed after retries: {type(last_error).__name__}") from last_error

    async def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for text in texts:
                response = await client.post(f"{self.base_url}/api/embed",
                    json={"model": settings.ollama_embedding_model, "input": text})
                response.raise_for_status()
                vectors.append(response.json()["embeddings"][0])
        return vectors

gateway = OllamaGateway()
