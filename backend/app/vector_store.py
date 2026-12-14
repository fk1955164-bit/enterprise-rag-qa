import os
import chromadb

CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./backend/chroma_db")
os.makedirs(CHROMA_PATH, exist_ok=True)

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(
    name="enterprise_docs",
    metadata={"hnsw:space": "cosine"},
)


def add_chunks_to_db(chunks: list[dict]) -> None:
    if not chunks:
        return
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
    )


def search_similar_chunks(
    query: str,
    top_k: int = 4,
    source_filter: str | None = None,
) -> list[dict]:
    if collection.count() == 0:
        return []

    where_clause = {"source": source_filter} if source_filter else None
    n_results = min(top_k, collection.count())

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where_clause,
    )

    matches: list[dict] = []
    if results.get("documents") and results["documents"][0]:
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            matches.append(
                {
                    "text": doc,
                    "source": meta.get("source", "Unknown"),
                    "page": meta.get("page", 0),
                }
            )
    return matches


def list_indexed_documents() -> tuple[list[str], int]:
    total = collection.count()
    if total == 0:
        return [], 0
    data = collection.get(include=["metadatas"])
    sources = sorted({m["source"] for m in data["metadatas"] if "source" in m})
    return sources, total


def clear_database() -> None:
    global collection
    client.delete_collection("enterprise_docs")
    collection = client.get_or_create_collection(
        name="enterprise_docs",
        metadata={"hnsw:space": "cosine"},
    )