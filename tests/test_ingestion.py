from __future__ import annotations

import io

import fitz
from docx import Document as DocxDocument
from PIL import Image

from src.ingestion import DocumentIngestor


class FakeVision:
    def __init__(self):
        self.calls = []

    def describe_image(
        self,
        image_bytes,
        mime_type,
        *,
        source_name,
        page_number=None,
    ):
        self.calls.append((source_name, page_number, mime_type, len(image_bytes)))
        return f"Visible title and value 42 from {source_name}."


def _png_bytes() -> bytes:
    output = io.BytesIO()
    Image.new("RGB", (80, 50), color=(25, 110, 117)).save(output, format="PNG")
    return output.getvalue()


def _docx_bytes() -> bytes:
    document = DocxDocument()
    document.add_paragraph("Multimodal retrieval project")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Metric"
    table.cell(0, 1).text = "Value"
    table.cell(1, 0).text = "Accuracy"
    table.cell(1, 1).text = "92%"
    output = io.BytesIO()
    document.save(output)
    return output.getvalue()


def _pdf_bytes() -> bytes:
    pdf = fitz.open()
    first = pdf.new_page()
    first.insert_text((72, 72), "First page native text")
    second = pdf.new_page()
    second.insert_text((72, 72), "Second page native text")
    data = pdf.tobytes()
    pdf.close()
    return data


def test_text_and_docx_ingestion(test_settings):
    vision = FakeVision()
    ingestor = DocumentIngestor(test_settings, vision)

    text_result = ingestor.ingest("notes.txt", b"Simple knowledge base text.")
    docx_result = ingestor.ingest("report.docx", _docx_bytes())

    assert text_result.documents[0].page_content == "Simple knowledge base text."
    assert "Accuracy | 92%" in docx_result.documents[0].page_content
    assert not vision.calls


def test_image_ingestion_generates_visual_document(test_settings):
    vision = FakeVision()
    result = DocumentIngestor(test_settings, vision).ingest("chart.png", _png_bytes())

    assert result.visual_calls == 1
    assert "value 42" in result.documents[0].page_content
    assert result.documents[0].metadata["content_type"] == "image"
    assert "/uploads/" in result.documents[0].metadata["image_path"]


def test_pdf_preserves_pages_and_caps_visual_calls(test_settings):
    vision = FakeVision()
    result = DocumentIngestor(test_settings, vision).ingest("report.pdf", _pdf_bytes())

    assert len(result.documents) == 2
    assert result.documents[0].metadata["page"] == 1
    assert result.documents[1].metadata["page"] == 2
    assert "First page native text" in result.documents[0].page_content
    assert "Second page native text" in result.documents[1].page_content
    assert result.visual_calls == 1
    assert len(result.warnings) == 1
