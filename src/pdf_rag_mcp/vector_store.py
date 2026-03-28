"""ChromaDB vector store wrapper for PDF chunks."""

from datetime import datetime, timezone

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from pdf_rag_mcp.chunker import Chunk
from pdf_rag_mcp.config import CHROMA_DIR, EMBEDDING_MODEL

COLLECTION_NAME = "pdf_chunks"


class VectorStore:
    """Manages PDF chunk storage and semantic search via ChromaDB."""

    def __init__(self, persist_dir: str | None = None):
        path = persist_dir or str(CHROMA_DIR)
        self._client = chromadb.PersistentClient(path=path)
        self._ef = SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)
        self._collection = self._client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self._ef,
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(self, chunks: list[Chunk], source_filename: str) -> int:
        """Add chunks to the vector store. Returns number of chunks added."""
        if not chunks:
            return 0

        ids = [f"{chunks[0].doc_id}_{c.chunk_index}" for c in chunks]
        documents = [c.text for c in chunks]
        metadatas = [
            {
                "doc_id": c.doc_id,
                "page_num": c.page_num,
                "chunk_index": c.chunk_index,
                "source_filename": source_filename,
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            }
            for c in chunks
        ]

        self._collection.add(ids=ids, documents=documents, metadatas=metadatas)
        return len(ids)

    def search(self, query: str, limit: int = 5, doc_id: str | None = None) -> list[dict]:
        """Semantic search across stored chunks.

        Returns list of results with text, score, and metadata.
        """
        where = {"doc_id": doc_id} if doc_id else None

        results = self._collection.query(
            query_texts=[query],
            n_results=limit,
            where=where,
        )

        hits = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                meta = results["metadatas"][0][i]
                distance = results["distances"][0][i] if results["distances"] else None
                hits.append(
                    {
                        "text": doc,
                        "score": round(1 - distance, 4) if distance is not None else None,
                        "page_num": meta["page_num"],
                        "chunk_index": meta["chunk_index"],
                        "source_filename": meta["source_filename"],
                        "doc_id": meta["doc_id"],
                    }
                )

        return hits

    def list_documents(self) -> list[dict]:
        """List all ingested documents with metadata."""
        all_meta = self._collection.get(include=["metadatas"])
        docs: dict[str, dict] = {}

        for meta in all_meta["metadatas"]:
            doc_id = meta["doc_id"]
            if doc_id not in docs:
                docs[doc_id] = {
                    "doc_id": doc_id,
                    "source_filename": meta["source_filename"],
                    "ingested_at": meta["ingested_at"],
                    "total_chunks": 0,
                    "pages": set(),
                }
            docs[doc_id]["total_chunks"] += 1
            docs[doc_id]["pages"].add(meta["page_num"])

        result = []
        for doc in docs.values():
            result.append(
                {
                    "doc_id": doc["doc_id"],
                    "source_filename": doc["source_filename"],
                    "ingested_at": doc["ingested_at"],
                    "total_chunks": doc["total_chunks"],
                    "total_pages": len(doc["pages"]),
                }
            )
        return result

    def delete_document(self, doc_id: str) -> int:
        """Delete all chunks for a document. Returns number of chunks deleted."""
        existing = self._collection.get(where={"doc_id": doc_id})
        if not existing["ids"]:
            return 0

        count = len(existing["ids"])
        self._collection.delete(ids=existing["ids"])
        return count

    def get_chunks_by_page(self, doc_id: str, page_num: int) -> list[dict]:
        """Get all chunks for a specific page of a document."""
        results = self._collection.get(
            where={"$and": [{"doc_id": doc_id}, {"page_num": page_num}]},
            include=["documents", "metadatas"],
        )

        chunks = []
        for i, doc in enumerate(results["documents"]):
            chunks.append(
                {
                    "text": doc,
                    "chunk_index": results["metadatas"][i]["chunk_index"],
                    "page_num": page_num,
                }
            )
        return sorted(chunks, key=lambda c: c["chunk_index"])
