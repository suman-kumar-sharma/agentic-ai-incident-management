"""Qdrant vector store using Ollama embeddings."""
import uuid
from qdrant_client import QdrantClient, models
from app.config import settings
from app.llm.ollama import gateway

class KnowledgeStore:
    def __init__(self):
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection = settings.qdrant_collection

    async def ensure_collection(self, dimension: int):
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(self.collection, vectors_config=models.VectorParams(size=dimension, distance=models.Distance.COSINE))

    async def upsert(self, chunks):
        if not chunks:
            return 0
        vectors = await gateway.embed([c.text for c in chunks])
        await self.ensure_collection(len(vectors[0]))
        points = [models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, c.chunk_id)), vector=v,
                  payload={"chunk_id":c.chunk_id,"text":c.text,"source":c.source,"page":c.page,**c.metadata})
                  for c,v in zip(chunks,vectors)]
        self.client.upsert(collection_name=self.collection, points=points, wait=True)
        return len(points)

    async def search(self, query: str, limit: int | None = None):
        vectors = await gateway.embed([query])
        if not self.client.collection_exists(self.collection):
            return []
        hits = self.client.query_points(collection_name=self.collection, query=vectors[0],
            limit=limit or settings.rag_top_k, with_payload=True).points
        return [{"text":h.payload.get("text",""),"source":h.payload.get("source","unknown"),
                 "page":h.payload.get("page"),"score":float(h.score)} for h in hits
                if h.score >= settings.rag_score_threshold]

store = KnowledgeStore()
