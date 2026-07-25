"""Load supported files and convert them into retrieval-ready documents."""

from __future__ import annotations

import hashlib
import io
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Protocol

import fitz
from docx import Document as DocxDocument
from langchain_core.documents import Document
from PIL import Image, UnidentifiedImageError

from src.config import Settings, ensure_within_workspace


SUPPORTED_EXTENSIONS = {".txt", ".md", ".docx", ".pdf", ".png", ".jpg", ".jpeg"}
MAX_FILE_BYTES = 50 * 1024 * 1024


class VisionDescriber(Protocol):
    def describe_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        *,
        source_name: str,
        page_number: int | None = None,
    ) -> str: ...


class IngestionError(ValueError):
    """A user-facing file ingestion error."""


@dataclass
class IngestionResult:
    documents: list[Document] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    visual_calls: int = 0


def _safe_filename(filename: str) -> str:
    basename = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]+", "_", basename).strip(" .")
    return cleaned or "uploaded_file"


def _decode_text(data: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp1252"):
        try:
            return data.decode(encoding).strip()
        except UnicodeDecodeError:
            continue
    raise IngestionError("The text file encoding is not supported.")


def _normalize_image(data: bytes, extension: str) -> tuple[bytes, str]:
    try:
        with Image.open(io.BytesIO(data)) as image:
            image.load()
            if extension == ".png" and image.mode in {"RGBA", "LA"}:
                normalized = image.convert("RGBA")
                mime_type = "image/png"
                output_format = "PNG"
            else:
                normalized = image.convert("RGB")
                mime_type = "image/jpeg"
                output_format = "JPEG"
            output = io.BytesIO()
            save_options = {"quality": 88, "optimize": True} if output_format == "JPEG" else {}
            normalized.save(output, format=output_format, **save_options)
            return output.getvalue(), mime_type
    except (UnidentifiedImageError, OSError) as exc:
        raise IngestionError("The uploaded image is invalid or corrupted.") from exc


class DocumentIngestor:
    def __init__(
        self,
        settings: Settings,
        vision: VisionDescriber,
        *,
        on_progress: Callable[[str], None] | None = None,
    ):
        self.settings = settings
        self.vision = vision
        self.on_progress = on_progress or (lambda _message: None)

    def ingest(self, filename: str, data: bytes) -> IngestionResult:
        if not data:
            raise IngestionError(f"{filename}: the uploaded file is empty.")
        if len(data) > MAX_FILE_BYTES:
            raise IngestionError(f"{filename}: files larger than 50 MB are not supported.")

        safe_name = _safe_filename(filename)
        extension = Path(safe_name).suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
            raise IngestionError(
                f"{filename}: unsupported format {extension or '(none)'}. "
                f"Supported formats: {supported}."
            )

        self.on_progress(f"Reading {safe_name}")
        if extension in {".txt", ".md"}:
            return self._ingest_text(safe_name, data)
        if extension == ".docx":
            return self._ingest_docx(safe_name, data)
        if extension == ".pdf":
            return self._ingest_pdf(safe_name, data)
        return self._ingest_image(safe_name, data, extension)

    def _stored_path(self, filename: str, data: bytes, directory: Path) -> Path:
        digest = hashlib.sha256(data).hexdigest()[:12]
        path = ensure_within_workspace(directory / f"{digest}_{filename}")
        path.write_bytes(data)
        return path

    def _metadata(
        self,
        *,
        filename: str,
        content_type: str,
        page: int | None = None,
        image_path: Path | None = None,
    ) -> dict[str, str | int]:
        metadata: dict[str, str | int] = {
            "source": filename,
            "filename": filename,
            "content_type": content_type,
        }
        if page is not None:
            metadata["page"] = page
        if image_path is not None:
            metadata["image_path"] = self.settings.relative_runtime_path(image_path)
        return metadata

    def _ingest_text(self, filename: str, data: bytes) -> IngestionResult:
        text = _decode_text(data)
        if not text:
            raise IngestionError(f"{filename}: no readable text was found.")
        self._stored_path(filename, data, self.settings.uploads_dir)
        return IngestionResult(
            documents=[
                Document(
                    page_content=text,
                    metadata=self._metadata(filename=filename, content_type="text"),
                )
            ]
        )

    def _ingest_docx(self, filename: str, data: bytes) -> IngestionResult:
        try:
            document = DocxDocument(io.BytesIO(data))
        except Exception as exc:
            raise IngestionError(f"{filename}: the DOCX file could not be opened.") from exc

        sections: list[str] = []
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
        sections.extend(text for text in paragraphs if text)

        for table_index, table in enumerate(document.tables, start=1):
            rows: list[str] = []
            for row in table.rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                if any(cells):
                    rows.append(" | ".join(cells))
            if rows:
                sections.append(f"Table {table_index}:\n" + "\n".join(rows))

        text = "\n\n".join(sections).strip()
        if not text:
            raise IngestionError(f"{filename}: no readable paragraphs or tables were found.")

        self._stored_path(filename, data, self.settings.uploads_dir)
        return IngestionResult(
            documents=[
                Document(
                    page_content=text,
                    metadata=self._metadata(filename=filename, content_type="docx"),
                )
            ]
        )

    def _ingest_image(
        self,
        filename: str,
        data: bytes,
        extension: str,
    ) -> IngestionResult:
        normalized, mime_type = _normalize_image(data, extension)
        normalized_extension = ".png" if mime_type == "image/png" else ".jpg"
        stored_name = f"{Path(filename).stem}{normalized_extension}"
        image_path = self._stored_path(
            stored_name,
            normalized,
            self.settings.uploads_dir,
        )
        self.on_progress(f"Analyzing image {filename} with the vision model")
        description = self.vision.describe_image(
            normalized,
            mime_type,
            source_name=filename,
        )
        content = f"Visual analysis of {filename}:\n{description}"
        return IngestionResult(
            documents=[
                Document(
                    page_content=content,
                    metadata=self._metadata(
                        filename=filename,
                        content_type="image",
                        image_path=image_path,
                    ),
                )
            ],
            visual_calls=1,
        )

    def _ingest_pdf(self, filename: str, data: bytes) -> IngestionResult:
        try:
            pdf = fitz.open(stream=data, filetype="pdf")
        except Exception as exc:
            raise IngestionError(f"{filename}: the PDF could not be opened.") from exc

        result = IngestionResult()
        self._stored_path(filename, data, self.settings.uploads_dir)
        try:
            if pdf.needs_pass:
                raise IngestionError(f"{filename}: password-protected PDFs are not supported.")
            if pdf.page_count == 0:
                raise IngestionError(f"{filename}: the PDF contains no pages.")

            if pdf.page_count > self.settings.max_visual_pages:
                result.warnings.append(
                    f"{filename}: visual analysis was limited to the first "
                    f"{self.settings.max_visual_pages} of {pdf.page_count} pages."
                )

            for index, page in enumerate(pdf):
                page_number = index + 1
                native_text = page.get_text("text").strip()
                visual_description = ""
                image_path: Path | None = None

                if page_number <= self.settings.max_visual_pages:
                    self.on_progress(
                        f"Rendering and analyzing {filename}, page {page_number}/{pdf.page_count}"
                    )
                    pixmap = page.get_pixmap(
                        matrix=fitz.Matrix(1.35, 1.35),
                        colorspace=fitz.csRGB,
                        alpha=False,
                    )
                    page_image = pixmap.tobytes("jpeg", jpg_quality=82)
                    page_image_name = f"{Path(filename).stem}_page_{page_number}.jpg"
                    image_path = self._stored_path(
                        page_image_name,
                        page_image,
                        self.settings.page_images_dir,
                    )
                    try:
                        visual_description = self.vision.describe_image(
                            page_image,
                            "image/jpeg",
                            source_name=filename,
                            page_number=page_number,
                        )
                        result.visual_calls += 1
                    except Exception as exc:
                        result.warnings.append(
                            f"{filename}, page {page_number}: visual analysis failed "
                            f"({type(exc).__name__}); native text was still indexed."
                        )

                content_parts = [f"Document: {filename}\nPage: {page_number}"]
                if native_text:
                    content_parts.append(f"Extracted text:\n{native_text}")
                if visual_description:
                    content_parts.append(f"Visual analysis:\n{visual_description}")
                if not native_text and not visual_description:
                    content_parts.append(
                        "No readable content was extracted from this page."
                    )

                result.documents.append(
                    Document(
                        page_content="\n\n".join(content_parts),
                        metadata=self._metadata(
                            filename=filename,
                            content_type="pdf_page",
                            page=page_number,
                            image_path=image_path,
                        ),
                    )
                )
        finally:
            pdf.close()
        return result
