"""PDF text extraction with OCR fallback and table detection."""

from dataclasses import dataclass, field
from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image

from pdf_rag_mcp.config import OCR_TEXT_THRESHOLD


@dataclass
class PageResult:
    """Extraction result for a single PDF page."""

    page_num: int
    text: str
    is_scanned: bool = False
    has_tables: bool = False
    tables: list[list[list[str]]] = field(default_factory=list)


@dataclass
class ExtractionResult:
    """Full extraction result for a PDF document."""

    filename: str
    total_pages: int
    pages: list[PageResult] = field(default_factory=list)


def extract_text_pymupdf(page: fitz.Page) -> str:
    """Extract text from a PyMuPDF page using layout-preserving mode."""
    blocks = page.get_text("blocks", sort=True)
    lines = [block[4].strip() for block in blocks if block[6] == 0]
    return "\n\n".join(line for line in lines if line)


def ocr_page(page: fitz.Page, dpi: int = 300) -> str:
    """OCR a page by rendering it as an image and running Tesseract."""
    pix = page.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    text = pytesseract.image_to_string(img)
    return text.strip()


def extract_tables_from_page(pdf_path: str, page_num: int) -> list[list[list[str]]]:
    """Extract tables from a specific page using pdfplumber.

    Returns a list of tables, where each table is a list of rows,
    and each row is a list of cell values.
    """
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        if page_num < len(pdf.pages):
            page = pdf.pages[page_num]
            raw_tables = page.extract_tables()
            for table in raw_tables:
                cleaned = [
                    [cell if cell is not None else "" for cell in row]
                    for row in table
                ]
                tables.append(cleaned)
    return tables


def extract_pdf(file_path: str) -> ExtractionResult:
    """Extract text and tables from a PDF file.

    Uses PyMuPDF for digital text extraction. Falls back to OCR
    via Tesseract for scanned pages (detected by low text density).
    Tables are extracted using pdfplumber.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")
    if not path.suffix.lower() == ".pdf":
        raise ValueError(f"Not a PDF file: {file_path}")

    doc = fitz.open(str(path))
    result = ExtractionResult(filename=path.name, total_pages=len(doc))

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = extract_text_pymupdf(page)
        is_scanned = len(text) < OCR_TEXT_THRESHOLD

        if is_scanned:
            try:
                text = ocr_page(page)
            except Exception:
                pass  # keep whatever text we got from PyMuPDF

        tables = extract_tables_from_page(str(path), page_num)

        result.pages.append(
            PageResult(
                page_num=page_num + 1,  # 1-indexed for users
                text=text,
                is_scanned=is_scanned,
                has_tables=len(tables) > 0,
                tables=tables,
            )
        )

    doc.close()
    return result


def tables_to_markdown(tables: list[list[list[str]]]) -> str:
    """Convert extracted tables to markdown format."""
    parts = []
    for i, table in enumerate(tables, 1):
        if not table:
            continue
        parts.append(f"### Table {i}\n")
        header = table[0]
        parts.append("| " + " | ".join(header) + " |")
        parts.append("| " + " | ".join("---" for _ in header) + " |")
        for row in table[1:]:
            # pad row if shorter than header
            padded = row + [""] * (len(header) - len(row))
            parts.append("| " + " | ".join(padded[: len(header)]) + " |")
        parts.append("")
    return "\n".join(parts)
