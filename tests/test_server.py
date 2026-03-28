"""Tests for the MCP server tools."""

import pytest

from fastmcp import Client

from pdf_rag_mcp.server import mcp


def extract_text(result) -> str:
    """Extract text content from a FastMCP CallToolResult."""
    if hasattr(result, "content"):
        parts = result.content if isinstance(result.content, list) else [result.content]
        return " ".join(getattr(p, "text", str(p)) for p in parts)
    if hasattr(result, "text"):
        return result.text
    return str(result)


@pytest.fixture
def sample_pdf(tmp_path):
    """Create a minimal valid PDF for testing."""
    import fitz

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "This is a test document about machine learning.")
    page.insert_text((72, 100), "Neural networks are a subset of machine learning.")
    page.insert_text((72, 128), "Deep learning uses multiple layers of neural networks.")

    page2 = doc.new_page()
    page2.insert_text((72, 72), "Python is a popular programming language.")
    page2.insert_text((72, 100), "It is widely used in data science and AI.")

    pdf_path = tmp_path / "test.pdf"
    doc.save(str(pdf_path))
    doc.close()
    return str(pdf_path)


@pytest.mark.asyncio
async def test_ingest_and_search(sample_pdf, tmp_path, monkeypatch):
    """Test full ingest -> search workflow."""
    from pdf_rag_mcp import server as srv
    from pdf_rag_mcp.vector_store import VectorStore

    srv._store = VectorStore(persist_dir=str(tmp_path / "chroma"))

    async with Client(mcp) as client:
        # Ingest
        result = await client.call_tool("pdf_ingest", {"file_path": sample_pdf})
        data = extract_text(result)
        assert "ingested" in data.lower() or "doc_id" in data.lower()

        # List documents
        result = await client.call_tool("pdf_list_documents", {})
        data = extract_text(result)
        assert "test.pdf" in data

        # Search
        result = await client.call_tool(
            "pdf_search", {"query": "machine learning", "limit": 3}
        )
        data = extract_text(result)
        assert "machine learning" in data.lower() or "results" in data.lower()


@pytest.mark.asyncio
async def test_ingest_file_not_found():
    """Test ingesting a non-existent file."""
    async with Client(mcp) as client:
        result = await client.call_tool(
            "pdf_ingest", {"file_path": "/nonexistent/file.pdf"}
        )
        data = extract_text(result)
        assert "not found" in data.lower() or "error" in data.lower()


@pytest.mark.asyncio
async def test_list_empty():
    """Test listing when no documents are ingested."""
    from pdf_rag_mcp import server as srv
    from pdf_rag_mcp.vector_store import VectorStore
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        srv._store = VectorStore(persist_dir=td)
        async with Client(mcp) as client:
            result = await client.call_tool("pdf_list_documents", {})
            data = extract_text(result)
            assert "no documents" in data.lower() or "[]" in data
