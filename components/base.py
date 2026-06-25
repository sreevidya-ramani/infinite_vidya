"""Component base class, registry, and SVG utilities."""

from __future__ import annotations
from typing import Dict, Type, Optional, List, Tuple
import textwrap
from PIL import ImageFont
import os

from config import FONTS_DIR
DEBUG_LAYOUT = True

# --- Registry ---

COMPONENTS: Dict[str, Type["Component"]] = {}


def register(component_type: str):
    """Decorator to register a component class."""
    def decorator(cls):
        COMPONENTS[component_type] = cls
        return cls
    return decorator


class Component:
    """Base class for all slide components."""

    def render(self, svg_parts: list, theme, variant, y_cursor: int, data: dict) -> int:
        """Render component and return new y_cursor position.

        Args:
            svg_parts: list to append SVG elements to
            theme: InfiniteVidyaTheme instance
            variant: ThemeVariant (light/dark colors)
            y_cursor: current vertical position
            data: component data from slide JSON

        Returns:
            Updated y_cursor after this component
        """
        raise NotImplementedError


# --- SVG Utilities ---

def escape_xml(text: str) -> str:
    """Escape special XML characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def svg_text(
    x: int,
    y: int,
    text: str,
    font_family: str = "Montserrat",
    font_size: int = 36,
    font_weight: str = "500",
    fill: str = "#111111",
    anchor: str = "start",
    dominant_baseline: str = "auto",
    letter_spacing: str = None,
    text_decoration: str = None,
) -> str:
    """Generate an SVG text element."""
    extras = ""
    if letter_spacing:
        extras += f' letter-spacing="{letter_spacing}"'
    if text_decoration:
        extras += f' text-decoration="{text_decoration}"'

    return (
        f'<text x="{x}" y="{y}" '
        f'font-family="{font_family}" font-size="{font_size}" '
        f'font-weight="{font_weight}" fill="{fill}" '
        f'text-anchor="{anchor}" dominant-baseline="{dominant_baseline}"'
        f'{extras}>'
        f'{escape_xml(text)}</text>'
    )


def svg_rect(
    x: int, y: int, w: int, h: int,
    fill: str = "#000",
    rx: int = 0,
    stroke: str = None,
    stroke_width: int = 2,
    opacity: float = 1.0,
) -> str:
    """Generate an SVG rect element."""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" opacity="{opacity}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{stroke_width}"'
    s += '/>'
    return s


def svg_circle(
    cx: int, cy: int, r: int,
    fill: str = "#000",
    stroke: str = None,
    stroke_width: int = 2,
) -> str:
    """Generate an SVG circle element."""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{stroke_width}"'
    s += '/>'
    return s


def svg_line(
    x1: int, y1: int, x2: int, y2: int,
    stroke: str = "#D89B00",
    stroke_width: int = 3,
    stroke_dasharray: str = None,
) -> str:
    """Generate an SVG line element."""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{stroke_width}"'
    if stroke_dasharray:
        s += f' stroke-dasharray="{stroke_dasharray}"'
    s += '/>'
    return s


# --- Text Measurement ---

_font_cache: Dict[str, ImageFont.FreeTypeFont] = {}


def _get_pil_font(family: str, weight: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a PIL font for measurement."""
    weight_map = {
        "800": "ExtraBold",
        "700": "Bold",
        "600": "SemiBold",
        "500": "Medium",
        "400": "Regular",
    }
    weight_name = weight_map.get(weight, weight)
    key = f"{family}-{weight_name}-{size}"

    if key not in _font_cache:
        font_path = os.path.join(FONTS_DIR, f"{family}-{weight_name}.ttf")
        if not os.path.exists(font_path):
            # Fallback to system
            font_path = os.path.expanduser(f"~/.local/share/fonts/{family}-{weight_name}.ttf")
        if os.path.exists(font_path):
            _font_cache[key] = ImageFont.truetype(font_path, size)
        else:
            _font_cache[key] = ImageFont.load_default()

    return _font_cache[key]


def measure_text(
    text: str,
    family: str = "Montserrat",
    weight: str = "500",
    size: int = 36,
) -> Tuple[int, int]:
    """Measure text width and height using PIL."""
    font = _get_pil_font(family, weight, size)
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def wrap_text(
    text: str,
    max_width: int,
    family: str = "Montserrat",
    weight: str = "500",
    size: int = 36,
) -> List[str]:
    """Word-wrap text to fit within max_width pixels."""
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        w, _ = measure_text(test_line, family, weight, size)
        if w <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines if lines else [text]


def render_multicolor_text(
    parts: list,
    x: int,
    y: int,
    font_family: str,
    font_size: int,
    default_weight: str,
    max_width: int,
    line_height_factor: float = 1.3,
) -> Tuple[str, int]:
    """Render multi-part text with different colors, supporting word wrap.

    Returns (svg_string, total_height).
    """
    # First, build a flat list of (word, color, weight, underline, underline_color)
    word_items = []
    for part in parts:
        text = part.get("text", "")
        color = part.get("color", "#111111")
        bold = part.get("bold", False)
        weight = "700" if bold else default_weight
        underline = part.get("underline", False)
        underline_color = part.get("underline_color", "#D89B00")

        # Split into words preserving trailing spaces
        words = text.split(" ")
        for i, w in enumerate(words):
            if not w and i > 0:
                continue
            # Always add trailing space — last word of a part still needs
            # separation from the next part's first word
            display = w + " "
            word_items.append({
                "text": display,
                "color": color,
                "weight": weight,
                "underline": underline,
                "underline_color": underline_color,
            })

    # Now wrap into lines
    line_height = int(font_size * line_height_factor)
    lines = []
    current_line = []
    current_width = 0

    for item in word_items:
        w, _ = measure_text(item["text"], font_family, item["weight"], font_size)
        if current_width + w > max_width and current_line:
            lines.append(current_line)
            current_line = []
            current_width = 0
        current_line.append({**item, "width": w})
        current_width += w

    if current_line:
        lines.append(current_line)

    # Render SVG using <tspan> for proper native text spacing
    svg = ""
    for line_idx, line in enumerate(lines):
        line_y = y + line_idx * line_height

        # Group consecutive items with same color/weight into spans
        spans = []
        for item in line:
            text = item["text"]
            # Keep the space in the rendered text for proper SVG spacing
            spans.append(item)

        # Build a single <text> element with <tspan> children
        svg += (
            f'<text x="{x}" y="{line_y}" '
            f'font-family="{font_family}" font-size="{font_size}" '
            f'font-weight="{default_weight}">'
        )

        cursor_x = x
        for item in spans:
            text_content = escape_xml(item["text"])
            svg += (
                f'<tspan fill="{item["color"]}" '
                f'font-weight="{item["weight"]}">'
                f'{text_content}</tspan>'
            )

        svg += '</text>\n'

        # Underlines need approximate positioning (measure-based)
        approx_x = x
        for item in spans:
            if item.get("underline"):
                stripped = item["text"].rstrip()
                text_w, _ = measure_text(stripped, font_family, item["weight"], font_size)
                underline_y = line_y + 6
                svg += (
                    f'<line x1="{approx_x}" y1="{underline_y}" '
                    f'x2="{approx_x + text_w}" y2="{underline_y}" '
                    f'stroke="{item["underline_color"]}" stroke-width="4" '
                    f'stroke-linecap="round"/>\n'
                )
            approx_x += item["width"]

    total_height = len(lines) * line_height
    return svg, total_height


def debug_rect(x, y, w, h):
    if not DEBUG_LAYOUT:
        return ""

    return (
        f'<rect x="{x}" y="{y}" '
        f'width="{w}" height="{h}" '
        f'fill="none" '
        f'stroke="#FF0000" '
        f'stroke-width="2"/>'
    )