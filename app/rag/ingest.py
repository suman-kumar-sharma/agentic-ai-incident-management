"""Ingest PDF, Markdown and text runbooks into the Qdrant knowledge collection."""
from pathlib import Path
from pypdf import PdfReader
from .chunking import split_text
from .store import store

SUPPORTED = {".pdf", ".md", ".txt"}

def extract(path: Path):
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return [(page.extract_text() or "", index + 1) for index, page in enumerate(reader.pages)]
    return [(path.read_text(encoding="utf-8"), None)]

async def ingest_file(path: Path):
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    chunks = []
    for text, page in extract(path):
        chunks.extend(split_text(text, path.name, page))
    count = await store.upsert(chunks)
    return {"source": path.name, "chunks_indexed": count}

async def retrieve(query: str):
    return await store.search(query)
