"""Tests for the PDF extraction module."""

import pytest

from pdf_rag_mcp.pdf_extractor import tables_to_markdown


class TestTablesToMarkdown:
    def test_simple_table(self):
        tables = [[["Name", "Age"], ["Alice", "30"], ["Bob", "25"]]]
        md = tables_to_markdown(tables)
        assert "| Name | Age |" in md
        assert "| --- | --- |" in md
        assert "| Alice | 30 |" in md
        assert "| Bob | 25 |" in md

    def test_multiple_tables(self):
        tables = [
            [["A", "B"], ["1", "2"]],
            [["X", "Y"], ["3", "4"]],
        ]
        md = tables_to_markdown(tables)
        assert "### Table 1" in md
        assert "### Table 2" in md

    def test_empty_tables(self):
        assert tables_to_markdown([]) == ""
        assert tables_to_markdown([[]]) == ""

    def test_short_row_gets_padded(self):
        tables = [[["A", "B", "C"], ["1"]]]
        md = tables_to_markdown(tables)
        # Row should be padded to match header length
        assert "| 1 |  |  |" in md


class TestExtractPdf:
    def test_file_not_found(self):
        from pdf_rag_mcp.pdf_extractor import extract_pdf

        with pytest.raises(FileNotFoundError):
            extract_pdf("/nonexistent/file.pdf")

    def test_not_a_pdf(self, tmp_path):
        from pdf_rag_mcp.pdf_extractor import extract_pdf

        txt_file = tmp_path / "test.txt"
        txt_file.write_text("hello")
        with pytest.raises(ValueError, match="Not a PDF"):
            extract_pdf(str(txt_file))
