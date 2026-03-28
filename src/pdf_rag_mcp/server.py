"""PDF RAG MCP Server — extract, chunk, embed, and search messy PDFs."""

import hashlib
from pathlib import Path

from fastmcp import FastMCP

from pdf_rag_mcp.chunker import chunk_pages
from pdf_rag_mcp.config import SEARCH_DEFAULT_LIMIT, SEARCH_MAX_LIMIT
from pdf_rag_mcp.pdf_extractor import extract_pdf, extract_tables_from_page, tables_to_markdown
from pdf_rag_mcp.vector_store import VectorStore

mcp = FastMCP(
    "PDF RAG",
    instructions=(
        "Search and analyze PDF documents. "
        "Use pdf_ingest to add PDFs, then pdf_search to find information. "
        "Handles scanned documents, multi-column layouts, and tables."
    ),
)

_store: VectorStore | None = None


def get_store() -> VectorStore:
    """Lazy-initialize the vector store."""
    global _store
    if _store is None:
        _store = VectorStore()
    return _store


def make_doc_id(file_path: str) -> str:
    """Generate a stable document ID from file path."""
    return hashlib.sha256(file_path.encode()).hexdigest()[:12]


@mcp.tool()
def pdf_ingest(file_path: str) -> dict:
    """Ingest a PDF file: extract text (with OCR fallback for scanned pages), split into chunks, generate embeddings, and store for search.

    Args:
        file_path: Absolute path to the PDF file to ingest.

    Returns:
        Document ID, filename, page count, chunk count, and pages that required OCR.
    """
    path = Path(file_path).resolve()
    if not path.exists():
        return {"error": f"File not found: {file_path}. Provide an absolute path to an existing PDF."}
    if not path.suffix.lower() == ".pdf":
        return {"error": f"Not a PDF file: {file_path}. Only .pdf files are supported."}

    doc_id = make_doc_id(str(path))
    store = get_store()

    # Check if already ingested
    existing = store.list_documents()
    for doc in existing:
        if doc["doc_id"] == doc_id:
            return {
                "error": f"Already ingested as doc_id={doc_id}. Use pdf_delete to re-ingest.",
                "doc_id": doc_id,
            }

    result = extract_pdf(str(path))
    pages_data = [{"page_num": p.page_num, "text": p.text} for p in result.pages]
    chunks = chunk_pages(pages_data, doc_id)
    chunks_added = store.add_chunks(chunks, result.filename)

    scanned_pages = [p.page_num for p in result.pages if p.is_scanned]

    return {
        "doc_id": doc_id,
        "filename": result.filename,
        "total_pages": result.total_pages,
        "total_chunks": chunks_added,
        "scanned_pages": scanned_pages,
        "status": "ingested",
    }


@mcp.tool()
def pdf_search(
    query: str,
    limit: int = SEARCH_DEFAULT_LIMIT,
    doc_id: str = "",
) -> dict:
    """Semantic search across all ingested PDFs. Returns the most relevant text chunks ranked by similarity.

    Args:
        query: Natural language search query.
        limit: Number of results to return (1-20, default 5).
        doc_id: Optional document ID to restrict search to a single PDF.

    Returns:
        Ranked list of matching text chunks with page numbers and similarity scores.
    """
    limit = max(1, min(limit, SEARCH_MAX_LIMIT))
    store = get_store()
    results = store.search(query, limit=limit, doc_id=doc_id or None)

    if not results:
        return {"results": [], "message": "No results found. Try a different query or ingest more PDFs."}

    return {"query": query, "total_results": len(results), "results": results}


@mcp.tool()
def pdf_get_page(doc_id: str, page_num: int) -> dict:
    """Get the full extracted text for a specific page of an ingested PDF.

    Args:
        doc_id: Document ID returned by pdf_ingest or pdf_list_documents.
        page_num: Page number (1-indexed).

    Returns:
        The reconstructed text of the requested page.
    """
    if page_num < 1:
        return {"error": "page_num must be >= 1."}

    store = get_store()
    chunks = store.get_chunks_by_page(doc_id, page_num)

    if not chunks:
        return {
            "error": f"No content found for doc_id={doc_id}, page {page_num}. "
            "Check doc_id with pdf_list_documents."
        }

    full_text = "\n\n".join(c["text"] for c in chunks)
    return {"doc_id": doc_id, "page_num": page_num, "text": full_text}


@mcp.tool()
def pdf_list_documents() -> dict:
    """List all ingested PDF documents with their metadata.

    Returns:
        List of documents with doc_id, filename, page count, chunk count, and ingest date.
    """
    store = get_store()
    docs = store.list_documents()

    if not docs:
        return {"documents": [], "message": "No documents ingested yet. Use pdf_ingest to add a PDF."}

    return {"total_documents": len(docs), "documents": docs}


@mcp.tool()
def pdf_delete(doc_id: str) -> dict:
    """Remove an ingested PDF and all its embeddings from the store.

    Args:
        doc_id: Document ID returned by pdf_ingest or pdf_list_documents.

    Returns:
        Confirmation with number of chunks removed.
    """
    store = get_store()
    deleted = store.delete_document(doc_id)

    if deleted == 0:
        return {
            "error": f"No document found with doc_id={doc_id}. "
            "Use pdf_list_documents to see available documents."
        }

    return {"doc_id": doc_id, "chunks_deleted": deleted, "status": "deleted"}


@mcp.tool()
def pdf_extract_tables(file_path: str, page_num: int) -> dict:
    """Extract tables from a specific page of a PDF and return them as markdown.

    Args:
        file_path: Absolute path to the PDF file.
        page_num: Page number to extract tables from (1-indexed).

    Returns:
        Tables formatted as markdown, or a message if no tables were found.
    """
    path = Path(file_path).resolve()
    if not path.exists():
        return {"error": f"File not found: {file_path}. Provide an absolute path to an existing PDF."}

    if page_num < 1:
        return {"error": "page_num must be >= 1."}

    tables = extract_tables_from_page(str(path), page_num - 1)  # convert to 0-indexed

    if not tables:
        return {
            "page_num": page_num,
            "message": f"No tables detected on page {page_num}. Try adjacent pages.",
        }

    markdown = tables_to_markdown(tables)
    return {
        "page_num": page_num,
        "tables_found": len(tables),
        "markdown": markdown,
    }


def main():
    """Entry point for the PDF RAG MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
