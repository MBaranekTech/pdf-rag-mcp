"""Configuration for PDF RAG MCP server."""

from pathlib import Path

DATA_DIR = Path.home() / ".pdf-rag-mcp"
CHROMA_DIR = DATA_DIR / "chroma_db"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

SEARCH_DEFAULT_LIMIT = 5
SEARCH_MAX_LIMIT = 20

OCR_TEXT_THRESHOLD = 50  # characters per page below which OCR kicks in
