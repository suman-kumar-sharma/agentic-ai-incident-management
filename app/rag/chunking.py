from dataclasses import dataclass
import hashlib

@dataclass
class Chunk:
    chunk_id: str
    text: str
    source: str
    page: int | None
    metadata: dict

def split_text(text: str, source: str, page: int | None = None, size: int = 900, overlap: int = 140) -> list[Chunk]:
    clean = " ".join(text.split())
    if not clean:
        return []
    if overlap >= size:
        raise ValueError("overlap must be smaller than chunk size")
    chunks = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + size)
        piece = clean[start:end].strip()
        if piece:
            identity = hashlib.sha256(f"{source}:{page}:{start}:{piece}".encode()).hexdigest()
            chunks.append(Chunk(identity, piece, source, page, {"start": start, "end": end}))
        if end == len(clean):
            break
        start = end - overlap
    return chunks
