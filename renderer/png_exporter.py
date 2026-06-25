"""PNG exporter - converts SVG strings to PNG files using CairoSVG."""

import os
import cairosvg


def svg_to_png(
    svg_string: str,
    output_path: str,
    width: int = 1080,
    height: int = 1350,
    scale: float = 1.0,
) -> str:
    """Convert SVG string to PNG file.

    Args:
        svg_string: Complete SVG markup
        output_path: Path for output PNG file
        width: Output width
        height: Output height
        scale: Scale factor (2.0 for retina)

    Returns:
        Path to the generated PNG file
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    cairosvg.svg2png(
        bytestring=svg_string.encode("utf-8"),
        write_to=output_path,
        output_width=int(width * scale),
        output_height=int(height * scale),
    )

    return output_path


def svg_to_png_bytes(svg_string: str, width: int = 1080, height: int = 1350) -> bytes:
    """Convert SVG string to PNG bytes (for in-memory use)."""
    return cairosvg.svg2png(
        bytestring=svg_string.encode("utf-8"),
        output_width=width,
        output_height=height,
    )
