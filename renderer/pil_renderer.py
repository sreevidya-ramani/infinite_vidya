"""Pillow-based slide renderer - draws directly to PNG.

Replaces CairoSVG for platforms where Cairo is unavailable (Windows).
Reads the same slide JSON format. Components are drawn via PIL ImageDraw.
"""

import os
import math
from typing import List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont

from config import FONTS_DIR, LOGO_PATH
from theme import InfiniteVidyaTheme, ThemeVariant


# ---------- Font loading ----------

_font_cache = {}


def get_font(family: str, weight: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a PIL font by family, weight, and size."""
    weight_map = {
        "800": "ExtraBold", "700": "Bold", "600": "SemiBold",
        "500": "Medium", "400": "Regular",
    }
    weight_name = weight_map.get(weight, weight)
    key = f"{family}-{weight_name}-{size}"

    if key not in _font_cache:
        path = os.path.join(FONTS_DIR, f"{family}-{weight_name}.ttf")
        if not os.path.exists(path):
            path = os.path.expanduser(f"~/.local/share/fonts/{family}-{weight_name}.ttf")
        if os.path.exists(path):
            _font_cache[key] = ImageFont.truetype(path, size)
        else:
            _font_cache[key] = ImageFont.load_default(size)

    return _font_cache[key]


def text_size(text: str, font: ImageFont.FreeTypeFont) -> Tuple[int, int]:
    """Measure text width and height."""
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def wrap_text_pil(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    """Word-wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        w, _ = text_size(test, font)
        if w <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [text]


# ---------- Color resolution ----------

def resolve_color(color_name: str, variant: ThemeVariant) -> str:
    """Map semantic color names to hex values."""
    cmap = {
        "black": variant.text_primary,
        "red": variant.accent_red,
        "gold": variant.accent_gold,
        "green": variant.accent_green,
        "white": "#FFFFFF",
    }
    return cmap.get(color_name, color_name)


# ---------- Drawing helpers ----------

def draw_circle(draw: ImageDraw.Draw, cx: int, cy: int, r: int,
                fill=None, outline=None, width=2):
    """Draw a circle centered at (cx, cy)."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                 fill=fill, outline=outline, width=width)


def draw_rounded_rect(draw: ImageDraw.Draw, xy, radius: int,
                      fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius,
                           fill=fill, outline=outline, width=width)


def draw_check_icon(draw: ImageDraw.Draw, cx: int, cy: int, r: int, color: str):
    """Draw a circled checkmark."""
    draw_circle(draw, cx, cy, r, outline=color, width=3)
    draw.line([(cx - 8, cy), (cx - 2, cy + 7), (cx + 10, cy - 7)],
              fill=color, width=3)


def draw_x_icon(draw: ImageDraw.Draw, cx: int, cy: int, r: int, color: str):
    """Draw a circled X mark."""
    draw_circle(draw, cx, cy, r, fill=color)
    draw.line([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill="white", width=3)
    draw.line([(cx + 7, cy - 7), (cx - 7, cy + 7)], fill="white", width=3)


def draw_simple_icon(draw: ImageDraw.Draw, name: str, cx: int, cy: int,
                     size: int, color: str):
    """Draw a simplified icon by name."""
    r = size // 2
    if name == "eye":
        draw_circle(draw, cx, cy, r - 2, outline=color, width=2)
        draw_circle(draw, cx, cy, r // 3, outline=color, width=2)
    elif name == "person":
        draw_circle(draw, cx, cy - r // 3, r // 3, outline=color, width=2)
        draw.arc([cx - r // 2, cy, cx + r // 2, cy + r],
                 start=180, end=0, fill=color, width=2)
    elif name == "target":
        draw_circle(draw, cx, cy, r - 2, outline=color, width=2)
        draw_circle(draw, cx, cy, r // 2, outline=color, width=2)
        draw_circle(draw, cx, cy, 3, fill=color)
    elif name == "warning":
        pts = [(cx, cy - r + 2), (cx + r - 2, cy + r - 4), (cx - r + 2, cy + r - 4)]
        draw.polygon(pts, outline=color, fill=None)
        draw.line([(cx, cy - 4), (cx, cy + 4)], fill=color, width=2)
        draw_circle(draw, cx, cy + 8, 2, fill=color)
    elif name == "clock":
        draw_circle(draw, cx, cy, r - 2, outline=color, width=2)
        draw.line([(cx, cy), (cx, cy - r // 2)], fill=color, width=2)
        draw.line([(cx, cy), (cx + r // 3, cy + 2)], fill=color, width=2)
    elif name == "search":
        draw_circle(draw, cx - 3, cy - 3, r // 2, outline=color, width=2)
        draw.line([(cx + r // 4, cy + r // 4), (cx + r - 4, cy + r - 4)],
                  fill=color, width=2)
    elif name == "lightbulb":
        draw_circle(draw, cx, cy - 4, r // 2, outline=color, width=2)
        draw.line([(cx - 4, cy + r // 2), (cx + 4, cy + r // 2)], fill=color, width=2)
    elif name == "briefcase":
        draw.rectangle([cx - r + 4, cy - r // 3, cx + r - 4, cy + r // 2],
                       outline=color, width=2)
        draw.line([(cx - r // 3, cy - r // 3), (cx - r // 3, cy - r // 2)],
                  fill=color, width=2)
        draw.line([(cx + r // 3, cy - r // 3), (cx + r // 3, cy - r // 2)],
                  fill=color, width=2)
    elif name == "building":
        draw.rectangle([cx - r + 4, cy - r + 2, cx + r - 4, cy + r - 2],
                       outline=color, width=2)
        for dy in range(-r // 2, r // 2, r // 3):
            for dx in [-r // 3, r // 3]:
                draw.rectangle([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3],
                               fill=color)
    elif name == "star":
        draw_circle(draw, cx, cy, r - 2, outline=color, width=2)
        # Simple star representation
        font = get_font("Montserrat", "500", size)
        draw.text((cx - size // 4, cy - size // 3), "★", fill=color, font=font)
    elif name == "document":
        draw.rectangle([cx - r + 6, cy - r + 2, cx + r - 6, cy + r - 2],
                       outline=color, width=2)
        for dy in range(0, r, r // 3):
            draw.line([(cx - r + 12, cy - r // 3 + dy), (cx + r - 12, cy - r // 3 + dy)],
                      fill=color, width=1)
    else:
        draw_circle(draw, cx, cy, r - 2, outline=color, width=2)


def draw_spark_lines(draw: ImageDraw.Draw, cx: int, cy: int, r: int, color: str):
    """Draw decorative spark lines around a circle."""
    for angle in [-45, -90, -135]:
        rad = math.radians(angle)
        sx = cx + int((r + 4) * math.cos(rad))
        sy = cy + int((r + 4) * math.sin(rad))
        ex = cx + int((r + 12) * math.cos(rad))
        ey = cy + int((r + 12) * math.sin(rad))
        draw.line([(sx, sy), (ex, ey)], fill=color, width=2)


# ---------- Multi-color text rendering ----------

def draw_multicolor_text(
    draw: ImageDraw.Draw, parts: list, x: int, y: int,
    font_family: str, font_size: int, default_weight: str,
    max_width: int, variant: ThemeVariant,
    line_height_factor: float = 1.35,
) -> int:
    """Render multi-part colored text with word wrap. Returns total height."""
    # Build flat word list
    word_items = []
    for part in parts:
        text = part.get("text", "")
        color = resolve_color(part.get("color", "black"), variant)
        bold = part.get("bold", False)
        weight = "700" if bold else default_weight
        underline = part.get("underline", False)
        ul_color = part.get("underline_color", variant.accent_gold)

        words = text.split(" ")
        for i, w in enumerate(words):
            if not w and i > 0:
                continue
            display = w + (" " if i < len(words) - 1 else "")
            font = get_font(font_family, weight, font_size)
            tw, _ = text_size(display, font)
            word_items.append({
                "text": display, "color": color, "weight": weight,
                "font": font, "width": tw,
                "underline": underline, "ul_color": ul_color,
            })

    # Wrap into lines
    line_height = int(font_size * line_height_factor)
    lines = []
    current_line = []
    current_width = 0
    for item in word_items:
        if current_width + item["width"] > max_width and current_line:
            lines.append(current_line)
            current_line = []
            current_width = 0
        current_line.append(item)
        current_width += item["width"]
    if current_line:
        lines.append(current_line)

    # Draw
    for line_idx, line in enumerate(lines):
        ly = y + line_idx * line_height
        cx = x
        for item in line:
            stripped = item["text"].rstrip()
            draw.text((cx, ly), stripped, fill=item["color"], font=item["font"])
            if item.get("underline"):
                tw, _ = text_size(stripped, item["font"])
                uly = ly + font_size + 4
                draw.line([(cx, uly), (cx + tw, uly)],
                          fill=item["ul_color"], width=4)
            cx += item["width"]

    return len(lines) * line_height


# ========== Component renderers ==========

def render_component(draw: ImageDraw.Draw, img: Image.Image,
                     comp: dict, theme: InfiniteVidyaTheme,
                     variant: ThemeVariant, y_cursor: int,
                     slide_data: dict) -> int:
    """Dispatch to the appropriate component renderer. Returns new y_cursor."""
    ctype = comp.get("type", "")
    renderer_map = {
        "logo": _render_logo,
        "slide_number": _render_slide_number,
        "dots": _render_dots,
        "title": _render_title,
        "body_text": _render_body_text,
        "gold_divider": _render_gold_divider,
        "stat_row": _render_stat_row,
        "checklist": _render_checklist,
        "bulletlist": _render_bulletlist,
        "cross_bullet": _render_cross_bullet,
        "icon_info_card": _render_icon_info_card,
        "numbered_list": _render_numbered_list,
        "icon_grid": _render_icon_grid,
        "callout_card": _render_callout_card,
        "warning_card": _render_warning_card,
        "cta_card": _render_cta_card,
        "cta_bar": _render_cta_bar,
        "footer_text": _render_footer_text,
        "footer_wave": _render_footer_wave,
        "swipe_arrow": _render_swipe_arrow,
        "growth_icon": _render_growth_icon,
    }
    fn = renderer_map.get(ctype)
    if fn:
        return fn(draw, img, comp, theme, variant, y_cursor, slide_data)
    return y_cursor


# ----- Fixed position components -----

def _render_logo(draw, img, comp, theme, variant, y, sd):
    if os.path.exists(LOGO_PATH):
        logo = Image.open(LOGO_PATH).convert("RGBA")
        # Scale to fit
        ratio = min(theme.logo_width / logo.width, theme.logo_height / logo.height)
        new_w = int(logo.width * ratio)
        new_h = int(logo.height * ratio)
        logo = logo.resize((new_w, new_h), Image.LANCZOS)
        lx = (theme.base_width - new_w) // 2
        ly = theme.logo_y
        img.paste(logo, (lx, ly), logo)
    return y


def _render_slide_number(draw, img, comp, theme, variant, y, sd):
    num = sd.get("slideNumber", "")
    if not num:
        return y
    w, h = theme.slide_num_width, theme.slide_num_height
    draw_rounded_rect(draw, (0, 0, w, h), radius=0, fill=variant.accent_gold)
    # Bottom-right corner rounded effect
    draw.rectangle([w - 15, h - 15, w, h], fill=variant.background)
    draw.pieslice([w - 30, h - 30, w, h], start=270, end=360, fill=variant.accent_gold)

    font = get_font(theme.heading_font, theme.heading_weight, theme.slide_number_size)
    tw, th = text_size(str(num), font)
    draw.text((w // 2 - tw // 2, h // 2 - th // 2 - 2), str(num),
              fill="white", font=font)
    return y


def _render_dots(draw, img, comp, theme, variant, y, sd):
    for row in range(theme.dots_rows):
        for col in range(theme.dots_cols):
            cx = theme.dots_x + col * theme.dots_spacing
            cy = theme.dots_y + row * theme.dots_spacing
            draw_circle(draw, cx, cy, theme.dots_radius, fill=variant.accent_gold)
    return y


def _render_footer_wave(draw, img, comp, theme, variant, y, sd):
    w = theme.base_width
    wave_y = theme.wave_y
    colors = variant.wave_colors
    base_color = colors[0] if colors else variant.accent_gold

    # Semi-transparent wave fills
    for offset, alpha in [(40, 25), (60, 20), (80, 15)]:
        yy = wave_y + offset
        for x in range(0, w, 2):
            wave_offset = int(15 * math.sin(x * 0.008 + offset * 0.1))
            py = yy + wave_offset
            draw.line([(x, py), (x, theme.base_height)],
                      fill=base_color + f"{alpha:02x}" if len(base_color) == 7 else base_color)

    # Visible wave stroke lines
    for offset, alpha_str in [(50, "99"), (70, "66"), (90, "40")]:
        yy = wave_y + offset
        points = []
        for x in range(0, w + 2, 4):
            wave_offset = int(20 * math.sin(x * 0.006 + offset * 0.15))
            points.append((x, yy + wave_offset))
        if len(points) > 1:
            stroke_color = base_color
            draw.line(points, fill=stroke_color, width=2)
    return y


def _render_swipe_arrow(draw, img, comp, theme, variant, y, sd):
    x = theme.swipe_x
    sy = theme.swipe_y
    font = get_font(theme.body_font, "600", theme.swipe_size)
    draw.text((x, sy - 10), "Swipe", fill=variant.accent_gold, font=font)
    # Arrow
    ax = x + 80
    ay = sy - 4
    draw.line([(ax, ay), (ax + 25, ay)], fill=variant.accent_gold, width=2)
    draw.line([(ax + 18, ay - 6), (ax + 25, ay), (ax + 18, ay + 6)],
              fill=variant.accent_gold, width=2)
    return y


def _render_growth_icon(draw, img, comp, theme, variant, y, sd):
    x = theme.base_width - 120
    gy = theme.wave_y - 40
    color = variant.accent_gold + "4D"  # 30% opacity approx
    points = [(x, gy + 40), (x + 15, gy + 25), (x + 30, gy + 30),
              (x + 45, gy + 10), (x + 60, gy + 15), (x + 75, gy)]
    draw.line(points, fill=variant.accent_gold, width=2)
    draw.line([(x + 65, gy - 5), (x + 75, gy), (x + 70, gy + 10)],
              fill=variant.accent_gold, width=2)
    return y


# ----- Flow components -----

def _render_title(draw, img, comp, theme, variant, y, sd):
    parts = comp.get("parts", [])
    if not parts:
        return y
    h = draw_multicolor_text(
        draw, parts, theme.content_x, y,
        theme.heading_font, theme.title_size, theme.heading_weight,
        theme.content_width, variant,
    )
    return y + h + theme.component_gap


def _render_body_text(draw, img, comp, theme, variant, y, sd):
    parts = comp.get("parts", [])
    text = comp.get("text", "")
    if parts:
        h = draw_multicolor_text(
            draw, parts, theme.content_x, y,
            theme.body_font, theme.body_large_size, theme.body_weight,
            theme.content_width, variant,
        )
        return y + h + theme.component_gap
    elif text:
        font = get_font(theme.body_font, theme.body_weight, theme.body_large_size)
        lines = wrap_text_pil(text, font, theme.content_width)
        for i, line in enumerate(lines):
            draw.text((theme.content_x, y + i * 48), line,
                      fill=variant.text_primary, font=font)
        return y + len(lines) * 48 + theme.component_gap
    return y


def _render_gold_divider(draw, img, comp, theme, variant, y, sd):
    x = theme.content_x
    w = comp.get("width", theme.divider_width)
    draw.line([(x, y), (x + w, y)], fill=variant.accent_gold, width=theme.divider_height)
    return y + theme.divider_height + theme.component_gap // 2


def _render_stat_row(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    x = theme.content_x
    current_y = y
    for i, item in enumerate(items):
        number = str(item.get("number", ""))
        label = item.get("label", "")

        num_font = get_font(theme.heading_font, theme.heading_weight, theme.stat_number_size)
        label_font = get_font(theme.heading_font, theme.heading_weight, theme.stat_label_size)

        draw.text((x, current_y), number, fill=variant.accent_gold, font=num_font)
        nw, _ = text_size(number, num_font)

        label_lines = label.split("\n")
        line_h = int(theme.stat_label_size * 1.2)
        for j, line in enumerate(label_lines):
            draw.text((x + nw + 20, current_y + 20 + j * line_h), line,
                      fill=variant.text_primary, font=label_font)

        block_h = max(130, 30 + len(label_lines) * line_h + 20)
        current_y += block_h

        if i < len(items) - 1:
            draw.line([(x, current_y), (x + int(theme.content_width * 0.6), current_y)],
                      fill=variant.accent_gold, width=1)
            current_y += 25

    return current_y + theme.component_gap


def _render_checklist(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    x = theme.content_x
    icon_r = theme.checklist_icon_size // 2
    text_x = x + theme.checklist_icon_size + 20
    item_h = 60
    font = get_font(theme.body_font, theme.body_weight, theme.body_size)

    for i, item in enumerate(items):
        iy = y + i * item_h
        draw_check_icon(draw, x + icon_r, iy + icon_r, icon_r, variant.accent_green)
        draw.text((text_x, iy + icon_r // 2), item,
                  fill=variant.text_primary, font=font)
        if i < len(items) - 1:
            div_y = iy + item_h - 5
            draw.line([(x, div_y), (x + theme.content_width, div_y)],
                      fill=variant.accent_gold, width=1)

    return y + len(items) * item_h + theme.component_gap


def _render_bulletlist(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    font = get_font(theme.body_font, theme.body_weight, theme.body_size)
    x = theme.content_x
    for i, item in enumerate(items):
        iy = y + i * 50
        draw_circle(draw, x + 6, iy + 8, 5, fill=variant.text_primary)
        draw.text((x + 25, iy), item, fill=variant.text_primary, font=font)
    return y + len(items) * 50 + theme.component_gap


def _render_cross_bullet(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    x = theme.content_x
    icon_r = 22
    text_x = x + icon_r * 2 + 20
    font = get_font(theme.body_font, theme.body_weight, theme.body_size)

    for i, item in enumerate(items):
        iy = y + i * 65
        draw_x_icon(draw, x + icon_r, iy + icon_r, icon_r, variant.accent_red)
        if isinstance(item, str):
            draw.text((text_x, iy + icon_r // 2), item,
                      fill=variant.text_primary, font=font)
        elif isinstance(item, dict) and "parts" in item:
            draw_multicolor_text(
                draw, item["parts"], text_x, iy + icon_r // 2,
                theme.body_font, theme.body_size, theme.body_weight,
                theme.content_width - text_x + x, variant,
            )

    return y + len(items) * 65 + theme.component_gap


def _render_icon_info_card(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    x = theme.content_x
    icon_r = 32
    bar_x = x + icon_r * 2 + 15
    text_x = bar_x + 15
    max_w = theme.content_width - (text_x - x)
    current_y = y

    for item in items:
        icon_name = item.get("icon", "eye")
        cx, cy = x + icon_r, current_y + icon_r

        draw_circle(draw, cx, cy, icon_r, fill="#FDF6E3")
        draw_spark_lines(draw, cx, cy, icon_r, variant.accent_gold)
        draw_simple_icon(draw, icon_name, cx, cy, 36, variant.text_primary)

        draw.rectangle([bar_x, current_y, bar_x + 3, current_y + icon_r * 2],
                       fill=variant.accent_gold)

        text = item.get("text", "")
        if isinstance(text, str):
            font = get_font(theme.body_font, theme.body_weight, theme.body_size)
            lines = wrap_text_pil(text, font, max_w)
            for j, line in enumerate(lines):
                draw.text((text_x, current_y + 10 + j * 42), line,
                          fill=variant.text_primary, font=font)
            block_h = max(icon_r * 2, len(lines) * 42)
        elif isinstance(text, list):
            h = draw_multicolor_text(
                draw, text, text_x, current_y + 10,
                theme.body_font, theme.body_size, theme.body_weight,
                max_w, variant,
            )
            block_h = max(icon_r * 2, h)
        else:
            block_h = icon_r * 2

        current_y += block_h + 20

    return current_y + theme.component_gap


def _render_numbered_list(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    header = comp.get("header", "")
    x = theme.content_x
    current_y = y

    if header:
        draw_simple_icon(draw, "search", x + 20, current_y + 20, 32, variant.text_primary)
        font = get_font(theme.heading_font, "700", theme.body_large_size)
        draw.text((x + 55, current_y + 8), header, fill=variant.text_primary, font=font)
        draw.line([(x + 55, current_y + 45), (x + 400, current_y + 45)],
                  fill=variant.accent_gold, width=2)
        current_y += 65

    icon_r = 28
    badge_r = theme.number_badge_size // 2
    text_x = x + icon_r * 2 + 25 + badge_r * 2 + 15
    title_font = get_font(theme.heading_font, "700", theme.numbered_item_title_size)
    desc_font = get_font(theme.body_font, theme.body_weight, theme.numbered_item_desc_size)
    max_w = theme.content_width - (text_x - x) - 20

    for i, item in enumerate(items):
        icon_name = item.get("icon", "document")
        title = item.get("title", "")
        desc = item.get("description", "")

        icon_cx = x + icon_r + 5
        icon_cy = current_y + icon_r + 5
        draw_circle(draw, icon_cx, icon_cy, icon_r + 4, fill="#FDE8E8")
        draw_simple_icon(draw, icon_name, icon_cx, icon_cy, 30, variant.text_primary)

        bar_x = x + icon_r * 2 + 15
        draw.rectangle([bar_x, current_y, bar_x + 3, current_y + icon_r * 2 + 10],
                       fill=variant.accent_gold)

        badge_cx = bar_x + 18 + badge_r
        badge_cy = current_y + badge_r + 5
        draw_circle(draw, badge_cx, badge_cy, badge_r, fill=variant.accent_red)
        num_font = get_font(theme.heading_font, "700", 22)
        nw, nh = text_size(str(i + 1), num_font)
        draw.text((badge_cx - nw // 2, badge_cy - nh // 2 - 2), str(i + 1),
                  fill="white", font=num_font)

        title_x = badge_cx + badge_r + 12
        draw.text((title_x, current_y + 5), title, fill=variant.text_primary, font=title_font)

        desc_lines = wrap_text_pil(desc, desc_font, max_w)
        for j, line in enumerate(desc_lines):
            draw.text((title_x, current_y + 38 + j * 34), line,
                      fill=variant.text_secondary, font=desc_font)

        block_h = max(icon_r * 2 + 20, 45 + len(desc_lines) * 34)
        current_y += block_h

        if i < len(items) - 1:
            draw.line([(x + 10, current_y), (x + theme.content_width - 10, current_y)],
                      fill=variant.accent_gold, width=1)
            current_y += 15

    return current_y + theme.component_gap


def _render_icon_grid(draw, img, comp, theme, variant, y, sd):
    items = comp.get("items", [])
    count = len(items)
    if count == 0:
        return y
    col_w = theme.content_width // count
    x_start = theme.content_x
    icon_r = theme.icon_grid_icon_size // 2
    label_font = get_font(theme.body_font, "600", theme.small_size)

    for i, item in enumerate(items):
        cx = x_start + i * col_w + col_w // 2
        cy = y + icon_r

        draw_circle(draw, cx, cy, icon_r + 5, fill="#FDF6E3")
        draw_simple_icon(draw, item.get("icon", "star"), cx, cy,
                         icon_r, variant.text_primary)

        label = item.get("label", "")
        label_lines = label.split("\n") if "\n" in label else wrap_text_pil(label, label_font, col_w - 20)
        for j, line in enumerate(label_lines):
            lw, _ = text_size(line, label_font)
            draw.text((cx - lw // 2, y + icon_r * 2 + 20 + j * 28), line,
                      fill=variant.text_primary, font=label_font)

        if i < count - 1:
            div_x = x_start + (i + 1) * col_w
            draw.line([(div_x, y), (div_x, y + icon_r * 2 + 60)],
                      fill=variant.accent_gold, width=1)

    return y + icon_r * 2 + 70 + theme.component_gap


def _render_callout_card(draw, img, comp, theme, variant, y, sd):
    parts = comp.get("parts", [])
    text = comp.get("text", "")
    x = theme.content_x
    w = theme.content_width
    padding = theme.card_padding

    if parts:
        # Measure height
        temp_img = Image.new("RGB", (1, 1))
        temp_draw = ImageDraw.Draw(temp_img)
        h = draw_multicolor_text(
            temp_draw, parts, 0, 0,
            theme.heading_font, theme.subtitle_size, theme.heading_weight,
            w - padding * 2, variant,
        )
    else:
        h = 50

    card_h = h + padding * 2 + 10
    draw_rounded_rect(draw, (x, y, x + w, y + card_h),
                      radius=theme.card_radius,
                      fill="#FDF6E3", outline=variant.accent_gold, width=2)

    if parts:
        draw_multicolor_text(
            draw, parts, x + padding, y + padding + 5,
            theme.heading_font, theme.subtitle_size, theme.heading_weight,
            w - padding * 2, variant,
        )
    elif text:
        font = get_font(theme.heading_font, theme.heading_weight, theme.subtitle_size)
        draw.text((x + padding, y + padding + 5), text,
                  fill=variant.text_primary, font=font)

    return y + card_h + theme.component_gap


def _render_warning_card(draw, img, comp, theme, variant, y, sd):
    text = comp.get("text", "")
    parts = comp.get("parts", [])
    icon = comp.get("icon", "lightbulb")
    x = theme.content_x
    w = theme.content_width
    padding = theme.card_padding
    card_h = 120

    draw_rounded_rect(draw, (x, y, x + w, y + card_h),
                      radius=theme.card_radius,
                      fill="#FDE8E8", outline=variant.accent_red, width=1)

    icon_r = 28
    icon_cx = x + padding + icon_r
    icon_cy = y + card_h // 2
    draw_circle(draw, icon_cx, icon_cy, icon_r, fill=variant.accent_red)
    draw_simple_icon(draw, icon, icon_cx, icon_cy, 28, "white")

    text_x = x + padding + icon_r * 2 + 15
    max_w = w - padding * 2 - icon_r * 2 - 20

    if parts:
        draw_multicolor_text(
            draw, parts, text_x, y + 25,
            theme.body_font, theme.body_size - 4, theme.body_weight,
            max_w, variant,
        )
    elif text:
        font = get_font(theme.body_font, theme.body_weight, theme.body_size - 4)
        lines = wrap_text_pil(text, font, max_w)
        for j, line in enumerate(lines):
            draw.text((text_x, y + 25 + j * 36), line,
                      fill=variant.text_primary, font=font)

    return y + card_h + theme.component_gap


def _render_cta_card(draw, img, comp, theme, variant, y, sd):
    headline = comp.get("headline", "")
    subtext = comp.get("subtext", "")
    x = theme.content_x
    w = theme.content_width
    h = theme.cta_card_height

    draw_rounded_rect(draw, (x, y, x + w, y + h),
                      radius=theme.card_radius,
                      fill="#111111", outline=variant.accent_gold, width=3)

    cx = x + w // 2
    h_font = get_font(theme.heading_font, theme.heading_weight, theme.cta_headline_size)
    hw, hh = text_size(headline, h_font)
    draw.text((cx - hw // 2, y + h // 2 - hh - 8), headline,
              fill=variant.accent_gold, font=h_font)

    if subtext:
        s_font = get_font(theme.heading_font, "700", theme.cta_subtext_size)
        sw, sh = text_size(subtext, s_font)
        draw.text((cx - sw // 2, y + h // 2 + 8), subtext,
                  fill="white", font=s_font)

    return y + h + theme.component_gap


def _render_cta_bar(draw, img, comp, theme, variant, y, sd):
    text = comp.get("text", "")
    subtext = comp.get("subtext", "")
    keyword = comp.get("keyword", "")
    x = theme.content_x - 10
    w = theme.content_width + 20
    h = theme.cta_bar_height
    cx = theme.base_width // 2

    draw_rounded_rect(draw, (x, y, x + w, y + h), radius=12, fill="#111111")

    font = get_font(theme.heading_font, theme.heading_weight, theme.cta_subtext_size + 4)
    text_y = y + h // 2 - 14 - (10 if subtext else 0)

    if keyword and keyword in text:
        prefix = text.split(keyword)[0]
        suffix = text.split(keyword)[1] if len(text.split(keyword)) > 1 else ""

        pw, _ = text_size(prefix.strip(), font)
        kw, kh = text_size(keyword, font)
        sw_val, _ = text_size(suffix.strip(), font) if suffix else (0, 0)
        total = pw + kw + 20 + sw_val
        sx = cx - total // 2

        draw.text((sx, text_y), prefix.strip(), fill="white", font=font)
        badge_x = sx + pw + 5
        draw_rounded_rect(draw, (badge_x - 4, text_y - 4, badge_x + kw + 8, text_y + kh + 6),
                          radius=6, fill=variant.accent_gold)
        draw.text((badge_x + 2, text_y), keyword, fill="#111111", font=font)
        if suffix:
            draw.text((badge_x + kw + 16, text_y), suffix.strip(), fill="white", font=font)
    else:
        tw, _ = text_size(text, font)
        draw.text((cx - tw // 2, text_y), text, fill="white", font=font)

    if subtext:
        sub_font = get_font(theme.heading_font, "600", theme.small_size)
        stw, _ = text_size(subtext, sub_font)
        draw.text((cx - stw // 2, y + h // 2 + 14), subtext,
                  fill=variant.accent_gold, font=sub_font)

    return y + h + theme.component_gap


def _render_footer_text(draw, img, comp, theme, variant, y, sd):
    text = comp.get("text", "Used by professionals preparing for their next role.")
    icon = comp.get("icon", "person")
    cx = theme.base_width // 2

    draw_circle(draw, cx - 150, y + 22, 22, outline=variant.accent_green, width=2)
    draw_simple_icon(draw, icon, cx - 150, y + 22, 20, variant.accent_green)

    font = get_font(theme.body_font, theme.body_weight, theme.caption_size)
    draw.text((cx - 120, y + 12), text, fill=variant.text_secondary, font=font)

    return y + 55


# ========== Main render function ==========

def render_slide_pil(
    slide_data: dict,
    theme: Optional[InfiniteVidyaTheme] = None,
    width: int = 1080,
    height: int = 1350,
) -> Image.Image:
    """Render a slide to a PIL Image.

    Args:
        slide_data: Slide JSON
        theme: Theme instance
        width: Output width
        height: Output height

    Returns:
        PIL Image
    """
    if theme is None:
        theme = InfiniteVidyaTheme()
    theme = theme.scale_all(width, height)

    variant_name = slide_data.get("variant", "light")
    variant = theme.get_variant(variant_name)

    img = Image.new("RGBA", (width, height), variant.background)
    draw = ImageDraw.Draw(img)

    # Fixed components
    fixed_types = {"logo", "slide_number", "dots", "footer_wave",
                   "swipe_arrow", "growth_icon"}
    y_cursor = theme.content_y_start

    for comp in slide_data.get("components", []):
        if comp.get("type") in fixed_types:
            render_component(draw, img, comp, theme, variant, y_cursor, slide_data)

    for comp in slide_data.get("components", []):
        if comp.get("type") not in fixed_types:
            y_cursor = render_component(draw, img, comp, theme, variant, y_cursor, slide_data)

    return img.convert("RGB")


def render_slide_to_png(
    slide_data: dict,
    output_path: str,
    theme: Optional[InfiniteVidyaTheme] = None,
    width: int = 1080,
    height: int = 1350,
) -> str:
    """Render slide to PNG file. Returns output path."""
    img = render_slide_pil(slide_data, theme, width, height)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    img.save(output_path, "PNG", quality=95)
    return output_path
