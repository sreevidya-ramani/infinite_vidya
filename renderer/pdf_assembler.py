"""PDF assembler - combines slide PNGs into a single carousel PDF."""

import os
from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from PIL import Image


def assemble_pdf(
    png_paths: list,
    output_path: str,
    width: int = 1080,
    height: int = 1350,
) -> str:
    """Combine PNG slide images into a single PDF.

    Args:
        png_paths: List of paths to PNG files in slide order
        output_path: Path for output PDF file
        width: Slide width in pixels
        height: Slide height in pixels

    Returns:
        Path to the generated PDF file
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Convert pixel dimensions to points (72 DPI base)
    # Scale to fit reasonable page size while maintaining aspect ratio
    max_page_width = 8.5 * inch  # Letter width
    scale = max_page_width / width
    page_w = width * scale
    page_h = height * scale

    c = canvas.Canvas(output_path, pagesize=(page_w, page_h))

    for png_path in png_paths:
        if not os.path.exists(png_path):
            print(f"  Warning: PNG not found: {png_path}")
            continue

        c.drawImage(
            png_path,
            0, 0,
            width=page_w,
            height=page_h,
            preserveAspectRatio=True,
        )
        c.showPage()

    c.save()
    return output_path
