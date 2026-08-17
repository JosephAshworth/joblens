import chromadb
from chromadb.config import Settings as ChromaSettings

from backend.app.config import settings

_chroma_client = None
_collection = None

COLLECTION_NAME = "job_descriptions"


def get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_collection():
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def add_chunks(
    document_id: int,
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]],
) -> None:
    collection = get_collection()
    ids = [f"doc_{document_id}_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "chunk_index": i,
        }
        for i in range(len(chunks))
    ]
    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def query_chunks(
    query_embedding: list[float],
    k: int = 5,
    document_ids: list[int] | None = None,
) -> dict:
    collection = get_collection()
    where_filter = None
    if document_ids:
        where_filter = {"document_id": {"$in": document_ids}}

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )
    return results


def delete_by_document_id(document_id: int) -> None:
    collection = get_collection()
    existing = collection.get(where={"document_id": document_id})
    if existing and existing["ids"]:
        collection.delete(ids=existing["ids"])


def get_chunks_by_document_id(document_id: int) -> list[str]:
    collection = get_collection()
    results = collection.get(
        where={"document_id": document_id},
        include=["documents", "metadatas"],
    )

    documents = results.get("documents", [])
    metadatas = results.get("metadatas", [])
    if not documents or not metadatas:
        return []

    indexed_chunks = list(zip(metadatas, documents))
    indexed_chunks.sort(key=lambda item: item[0].get("chunk_index", 0))
    return [chunk_text for _, chunk_text in indexed_chunks]


def reset_for_testing():
    """Reset singletons for test isolation."""
    global _chroma_client, _collection
    _chroma_client = None
    _collection = None
