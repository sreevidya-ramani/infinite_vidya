"""Icon info card - items rendered inside bordered cards with large icons.

Reference style: rounded bordered card with icon circle on left,
gold vertical bar, and text on right.
"""

import math
from components.base import (
    Component, register, svg_circle, svg_text, svg_rect, svg_line,
    render_multicolor_text, wrap_text, escape_xml,
)

# Simple SVG icon paths keyed by name
ICONS = {
    "eye": '<circle cx="0" cy="0" r="16" fill="none" stroke="currentColor" stroke-width="2.5"/>'
           '<circle cx="0" cy="0" r="6" fill="none" stroke="currentColor" stroke-width="2.5"/>'
           '<circle cx="0" cy="0" r="2" fill="currentColor"/>',
    "person": '<circle cx="0" cy="-10" r="8" fill="none" stroke="currentColor" stroke-width="2.5"/>'
              '<path d="M-14,14 Q-14,2 0,2 Q14,2 14,14" fill="none" stroke="currentColor" stroke-width="2.5"/>',
    "target": '<circle cx="0" cy="0" r="20" fill="none" stroke="currentColor" stroke-width="2.5"/>'
              '<circle cx="0" cy="0" r="13" fill="none" stroke="currentColor" stroke-width="2.5"/>'
              '<circle cx="0" cy="0" r="6" fill="none" stroke="currentColor" stroke-width="2.5"/>'
              '<circle cx="0" cy="0" r="2" fill="currentColor"/>'
              '<line x1="3" y1="-3" x2="18" y2="-18" stroke="currentColor" stroke-width="2.5"/>'
              '<path d="M10,-18 L18,-18 L18,-10" fill="none" stroke="currentColor" stroke-width="2.5"/>',
    "warning": '<path d="M0,-22 L22,18 L-22,18 Z" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>'
               '<line x1="0" y1="-8" x2="0" y2="6" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>'
               '<circle cx="0" cy="12" r="2" fill="currentColor"/>',
    "clock": '<circle cx="0" cy="0" r="20" fill="none" stroke="currentColor" stroke-width="2.5"/>'
             '<line x1="0" y1="0" x2="0" y2="-12" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>'
             '<line x1="0" y1="0" x2="8" y2="4" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>',
    "search": '<circle cx="-4" cy="-4" r="14" fill="none" stroke="currentColor" stroke-width="2.5"/>'
              '<line x1="6" y1="6" x2="18" y2="18" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
    "lightbulb": '<path d="M0,-18 Q16,-18 16,-2 Q16,8 5,13 L-5,13 Q-16,8 -16,-2 Q-16,-18 0,-18Z" fill="none" stroke="currentColor" stroke-width="2.5"/>'
                 '<line x1="-5" y1="16" x2="5" y2="16" stroke="currentColor" stroke-width="2.5"/>'
                 '<line x1="-4" y1="19" x2="4" y2="19" stroke="currentColor" stroke-width="2.5"/>',
    "briefcase": '<rect x="-18" y="-10" width="36" height="26" rx="3" fill="none" stroke="currentColor" stroke-width="2.5"/>'
                 '<path d="M-9,-10 L-9,-15 Q-9,-18 -6,-18 L6,-18 Q9,-18 9,-15 L9,-10" fill="none" stroke="currentColor" stroke-width="2.5"/>',
    "building": '<rect x="-16" y="-20" width="32" height="40" rx="2" fill="none" stroke="currentColor" stroke-width="2.5"/>'
                '<rect x="-10" y="-14" width="7" height="6" fill="currentColor"/>'
                '<rect x="3" y="-14" width="7" height="6" fill="currentColor"/>'
                '<rect x="-10" y="-4" width="7" height="6" fill="currentColor"/>'
                '<rect x="3" y="-4" width="7" height="6" fill="currentColor"/>'
                '<rect x="-5" y="8" width="10" height="12" fill="currentColor"/>',
    "star": '<path d="M0,-20 L5,-7 L19,-7 L8,2 L12,16 L0,8 L-12,16 L-8,2 L-19,-7 L-5,-7Z" fill="none" stroke="currentColor" stroke-width="2.5"/>',
    "document": '<path d="M-14,-20 L8,-20 L18,-10 L18,20 L-14,20 Z" fill="none" stroke="currentColor" stroke-width="2.5"/>'
                '<path d="M8,-20 L8,-10 L18,-10" fill="none" stroke="currentColor" stroke-width="2.5"/>',
}

# Card style per icon type
CARD_STYLES = {
    "warning": {"bg": "#FDE8E8", "border": "#E8AAAA", "icon_color": "#C40000"},
    "lightbulb": {"bg": "#FDE8E8", "border": "#E8AAAA", "icon_color": "#C40000"},
    "_default": {"bg": "#FDF6E3", "border": "#E8D5A0", "icon_color": "#C40000"},
}


def render_icon(name: str, cx: int, cy: int, color: str, size: int = 50) -> str:
    """Render a named SVG icon centered at (cx, cy)."""
    icon_svg = ICONS.get(name, ICONS["eye"])
    scale = size / 50
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})" '
        f'style="color:{color}">{icon_svg}</g>'
    )


@register("icon_info_card")
class IconInfoCardComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        x = theme.content_x
        w = theme.content_width
        current_y = y_cursor
        card_padding = 20
        icon_area_w = 110  # Width reserved for icon
        bar_x = x + icon_area_w
        text_x = bar_x + 15
        max_text_w = w - icon_area_w - 30

        for item in items:
            icon_name = item.get("icon", "eye")
            style = CARD_STYLES.get(icon_name, CARD_STYLES["_default"])

            # Measure text to determine card height
            text = item.get("text", "")
            if isinstance(text, str):
                lines = wrap_text(text, max_text_w, theme.body_font, theme.body_weight, theme.body_size)
                text_h = len(lines) * 44
            elif isinstance(text, list):
                text_h = 100  # Approximate for multi-color parts
            else:
                text_h = 60

            card_h = max(120, text_h + card_padding * 2)

            # Card background with border
            svg_parts.append(svg_rect(
                x, current_y, w, card_h,
                fill=style["bg"], rx=16,
                stroke=style["border"], stroke_width=2,
            ))

            # Icon circle background
            icon_cx = x + icon_area_w // 2
            icon_cy = current_y + card_h // 2
            icon_r = 38
            svg_parts.append(svg_circle(icon_cx, icon_cy, icon_r,
                                        fill=style["bg"]))

            # Icon
            svg_parts.append(render_icon(icon_name, icon_cx, icon_cy,
                                         style["icon_color"], 50))

            # Vertical gold bar separator
            svg_parts.append(svg_rect(
                bar_x, current_y + card_padding, 3,
                card_h - card_padding * 2,
                fill=variant.accent_gold,
            ))

            # Text
            if isinstance(text, str):
                for j, line in enumerate(lines):
                    svg_parts.append(svg_text(
                        text_x, current_y + card_padding + 28 + j * 44,
                        line,
                        font_family=theme.body_font,
                        font_size=theme.body_size,
                        font_weight="600",
                        fill=variant.text_primary,
                    ))
            elif isinstance(text, list):
                color_map = {"black": variant.text_primary, "red": variant.accent_red, "gold": variant.accent_gold}
                resolved = [{**p, "color": color_map.get(p.get("color", "black"), p.get("color", variant.text_primary))} for p in text]
                svg_str, h = render_multicolor_text(
                    resolved, text_x, current_y + card_padding + 28,
                    font_family=theme.body_font,
                    font_size=theme.body_size,
                    default_weight="600",
                    max_width=max_text_w,
                )
                svg_parts.append(svg_str)

            current_y += card_h + 15

        return current_y + theme.component_gap
