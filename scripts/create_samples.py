"""Generate synthetic, non-sensitive files for live MVP validation."""

from __future__ import annotations

from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLES_DIR = PROJECT_ROOT / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)


def create_chart() -> Path:
    path = SAMPLES_DIR / "sample_chart.png"
    image = Image.new("RGB", (1000, 600), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=28)
    small = ImageFont.load_default(size=22)

    draw.text((55, 35), "Synthetic Equipment Quality Checks", fill="#17324d", font=font)
    draw.text((55, 82), "Project VLM-042", fill="#4c6175", font=small)

    values = [("Q1", 65), ("Q2", 78), ("Q3", 92)]
    baseline = 510
    left = 150
    bar_width = 150
    gap = 100
    colors = ["#5aa9a5", "#308c91", "#0b6e75"]
    draw.line((95, baseline, 920, baseline), fill="#5b6770", width=3)
    draw.line((95, 160, 95, baseline), fill="#5b6770", width=3)

    for index, ((label, value), color) in enumerate(zip(values, colors)):
        x0 = left + index * (bar_width + gap)
        height = value * 3
        y0 = baseline - height
        draw.rectangle((x0, y0, x0 + bar_width, baseline), fill=color)
        draw.text((x0 + 48, baseline + 16), label, fill="#17324d", font=small)
        draw.text((x0 + 46, y0 - 34), f"{value}%", fill="#17324d", font=small)

    draw.text(
        (130, 555),
        "Target: 90%  |  Q3 exceeded the target by 2 percentage points.",
        fill="#17324d",
        font=small,
    )
    image.save(path, format="PNG")
    return path


def create_pdf(chart_path: Path) -> Path:
    path = SAMPLES_DIR / "sample_report.pdf"
    pdf = fitz.open()
    page = pdf.new_page(width=595, height=842)
    page.insert_text(
        (55, 65),
        "Synthetic Multimodal RAG Validation Report",
        fontsize=18,
        color=(0.07, 0.20, 0.30),
    )
    page.insert_textbox(
        fitz.Rect(55, 100, 540, 240),
        (
            "Project code: VLM-042\n\n"
            "The quality-check target is 90 percent. The third-quarter result "
            "was 92 percent, exceeding the target by 2 percentage points.\n\n"
            "This document contains only synthetic demonstration data."
        ),
        fontsize=12,
        lineheight=1.4,
    )
    page.insert_image(fitz.Rect(55, 280, 540, 570), filename=str(chart_path))
    page.insert_text(
        (55, 615),
        "Figure 1 - Synthetic equipment quality checks by quarter.",
        fontsize=10,
        color=(0.25, 0.32, 0.38),
    )

    second = pdf.new_page(width=595, height=842)
    second.insert_text((55, 65), "Implementation Notes", fontsize=18)
    second.insert_textbox(
        fitz.Rect(55, 105, 540, 340),
        (
            "The assistant uses LangChain for document processing and orchestration. "
            "It creates multilingual text embeddings locally and stores them in a "
            "FAISS vector index. Gemini receives only the retrieved context and up "
            "to two associated source images when producing an answer."
        ),
        fontsize=12,
        lineheight=1.5,
    )
    pdf.save(path)
    pdf.close()
    return path


if __name__ == "__main__":
    chart = create_chart()
    report = create_pdf(chart)
    print(chart)
    print(report)

