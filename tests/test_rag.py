from __future__ import annotations

from langchain_core.documents import Document
from PIL import Image

from src.rag import MultimodalRAG


class FakeStore:
    def __init__(self, documents, visual_documents=None):
        self.documents = documents
        self.visual_documents = visual_documents or []

    def search(self, query, *, k=None):
        return self.documents[:k]

    def search_by_content_types(self, query, content_types, *, k):
        return self.visual_documents[:k]


class FakeAnsweringVision:
    def __init__(self):
        self.last_context = ""
        self.last_images = []

    def answer_multimodal(self, *, question, context, images):
        self.last_context = context
        self.last_images = images
        return "The visual value is 42 [1]."


def test_rag_sends_retrieved_visual_and_returns_source(test_settings):
    image_path = test_settings.page_images_dir / "page.jpg"
    Image.new("RGB", (20, 20), "white").save(image_path)
    relative_path = test_settings.relative_runtime_path(image_path)
    document = Document(
        page_content="Visual analysis: the chart value is 42.",
        metadata={
            "filename": "report.pdf",
            "page": 3,
            "content_type": "pdf_page",
            "image_path": relative_path,
        },
    )
    vision = FakeAnsweringVision()
    rag = MultimodalRAG(
        test_settings,
        FakeStore([(document, 0.12)]),
        vision,
    )

    result = rag.answer("What is the chart value?")

    assert result.answer.endswith("[1].")
    assert result.sources[0].label == "[1] report.pdf, page 3"
    assert result.sources[0].image_used
    assert len(vision.last_images) == 1
    assert "[1] Source: report.pdf, page 3" in vision.last_context


def test_generic_image_question_prioritizes_standalone_image(test_settings):
    pdf_image = test_settings.page_images_dir / "letter.jpg"
    horse_image = test_settings.uploads_dir / "horse.jpg"
    Image.new("RGB", (20, 20), "white").save(pdf_image)
    Image.new("RGB", (20, 20), "brown").save(horse_image)
    pdf_document = Document(
        page_content="Extracted text: application letter.",
        metadata={
            "filename": "letter.pdf",
            "page": 1,
            "content_type": "pdf_page",
            "image_path": test_settings.relative_runtime_path(pdf_image),
            "chunk_id": 1,
        },
    )
    image_document = Document(
        page_content="Visual analysis: a brown horse in a green field.",
        metadata={
            "filename": "horse.jpg",
            "content_type": "image",
            "image_path": test_settings.relative_runtime_path(horse_image),
            "chunk_id": 2,
        },
    )
    vision = FakeAnsweringVision()
    store = FakeStore(
        [(pdf_document, 0.2)],
        visual_documents=[(image_document, 0.3)],
    )
    result = MultimodalRAG(test_settings, store, vision).answer(
        "Can you describe the image in the knowledge base?"
    )

    assert result.sources[0].filename == "horse.jpg"
    assert len(result.sources) == 1
    assert result.sources[0].image_used
    assert len(vision.last_images) == 1
    assert vision.last_images[0].path == horse_image
