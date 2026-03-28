"""Tests for the text chunking module."""

from pdf_rag_mcp.chunker import Chunk, chunk_pages, split_text


class TestSplitText:
    def test_short_text_single_chunk(self):
        text = "hello world foo bar"
        chunks = split_text(text, chunk_size=10, overlap=2)
        assert len(chunks) == 1
        assert chunks[0] == "hello world foo bar"

    def test_splits_into_overlapping_chunks(self):
        words = [f"word{i}" for i in range(20)]
        text = " ".join(words)
        chunks = split_text(text, chunk_size=10, overlap=3)
        assert len(chunks) == 3
        # Second chunk should start 7 words in (10 - 3 overlap)
        assert chunks[1].startswith("word7")
        assert chunks[2].startswith("word14")

    def test_empty_text(self):
        assert split_text("") == []
        assert split_text("   ") == []

    def test_exact_chunk_size(self):
        words = [f"w{i}" for i in range(10)]
        text = " ".join(words)
        chunks = split_text(text, chunk_size=10, overlap=2)
        assert len(chunks) == 1


class TestChunkPages:
    def test_chunks_multiple_pages(self):
        pages = [
            {"page_num": 1, "text": " ".join(f"a{i}" for i in range(15))},
            {"page_num": 2, "text": " ".join(f"b{i}" for i in range(15))},
        ]
        chunks = chunk_pages(pages, doc_id="test123", chunk_size=10, overlap=2)
        assert all(isinstance(c, Chunk) for c in chunks)
        assert all(c.doc_id == "test123" for c in chunks)
        # Each page of 15 words with chunk_size=10 and overlap=2 -> 2 chunks per page
        assert len(chunks) == 4
        # Check page nums preserved
        assert chunks[0].page_num == 1
        assert chunks[2].page_num == 2
        # Check global index is sequential
        assert [c.chunk_index for c in chunks] == [0, 1, 2, 3]

    def test_empty_page(self):
        pages = [{"page_num": 1, "text": ""}]
        chunks = chunk_pages(pages, doc_id="x")
        assert chunks == []
