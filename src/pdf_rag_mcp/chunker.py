"""Smart text chunking with page metadata preservation."""

from dataclasses import dataclass

from pdf_rag_mcp.config import CHUNK_OVERLAP, CHUNK_SIZE


@dataclass
class Chunk:
    """A text chunk with metadata."""

    text: str
    page_num: int
    chunk_index: int
    doc_id: str = ""


def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks by word count.

    Splits on word boundaries to avoid cutting words in half.
    Each chunk overlaps with the next by `overlap` words.
    """
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        if end >= len(words):
            break
        start = end - overlap

    return chunks


def chunk_pages(
    pages: list[dict],
    doc_id: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[Chunk]:
    """Chunk extracted pages into overlapping text chunks.

    Args:
        pages: List of dicts with 'page_num' and 'text' keys.
        doc_id: Document identifier to attach to each chunk.
        chunk_size: Target words per chunk.
        overlap: Word overlap between consecutive chunks.

    Returns:
        List of Chunk objects with metadata.
    """
    all_chunks = []
    global_index = 0

    for page in pages:
        text = page["text"]
        page_num = page["page_num"]

        page_chunks = split_text(text, chunk_size, overlap)
        for chunk_text in page_chunks:
            all_chunks.append(
                Chunk(
                    text=chunk_text,
                    page_num=page_num,
                    chunk_index=global_index,
                    doc_id=doc_id,
                )
            )
            global_index += 1

    return all_chunks
