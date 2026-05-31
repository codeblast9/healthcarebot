"""
extractor.py — Step 1 of the RAG pipeline

Responsibility: Given a PDF file path, extract raw text from every page.
Two strategies:
  - PyPDF  : fast, works on text-based PDFs
  - Gemini : used as fallback when PyPDF finds no text (scanned pages)
Output: list of (page_number, text, method_used)
"""

import base64
import logging

import fitz  
import google.genai as genai
from pypdf import PdfReader

from app.config import settings

logger = logging.getLogger(__name__)

# If a page has fewer than this many characters, treat it as scanned
MIN_TEXT_LENGTH = 50


def _render_page_as_image(pdf_path: str, page_number: int) -> bytes:
    """Renders a single PDF page to PNG bytes using PyMuPDF."""
    doc = fitz.open(pdf_path)
    pix = doc[page_number].get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
    img_bytes = pix.tobytes("png")
    print(img_bytes)
    doc.close()
    return img_bytes


def _ocr_with_gemini(pdf_path: str, page_number: int) -> str:
    """
    Sends a page image to Gemini Vision and returns extracted text.
    Only called when PyPDF finds no usable text.
    """
    img_bytes = _render_page_as_image(pdf_path, page_number)
    print(pdf_path)
    print(page_number)
    print(img_bytes)

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=[
            {
                "mime_type": "image/png",
                "data": base64.b64encode(img_bytes).decode("utf-8"),
            },
            (
                "You are a medical document OCR system. "
                "Extract ALL text exactly as it appears on this page. "
                "Output plain text only — no markdown, no commentary."
            ),
        ],
    )
    print(response.model_status)
    return getattr(response, "text", "").strip()


def extract_pages(pdf_path: str, filename: str) -> list[dict]:
    """
    Main function. Extracts text from every page in the PDF.

    Returns a list of dicts, one per page that had extractable text:
    [
        { "page": 1, "text": "...", "method": "pypdf" },
        { "page": 2, "text": "...", "method": "gemini_ocr" },
        ...
    ]

    Pages where both methods fail are skipped with a warning log.
    """
    reader = PdfReader(pdf_path)
    results = []

    for page_num in range(len(reader.pages)):
        # Try PyPDF first
        try:
            text = (reader.pages[page_num].extract_text() or "").strip()
        except Exception:
            text = ""

        if len(text) >= MIN_TEXT_LENGTH:
            method = "pypdf"
        else:
            logger.info(f"[{filename}] Page {page_num + 1}: scanned → Gemini OCR")
            try:
                text = _ocr_with_gemini(pdf_path, page_num)
                print(text)
                method = "gemini_ocr"
                print(method)
            except Exception as e:
                logger.error(f"[{filename}] Page {page_num + 1}: OCR failed — {e}")
                continue  

        if text:
            results.append({
                "page":   page_num + 1,  
                "text":   text,
                "method": method,
            })
        else:
            logger.warning(f"[{filename}] Page {page_num + 1}: no text extracted")

    return results