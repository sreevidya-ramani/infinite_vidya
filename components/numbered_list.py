"""Numbered list component - numbered items with icons, titles, and descriptions."""

from components.base import Component, register, svg_text, svg_circle, svg_rect, svg_line, wrap_text
from components.icon_info_card import render_icon


@register("numbered_list")
class NumberedListComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        header = data.get("header", "")
        if not items:
            return y_cursor

        x = theme.content_x
        current_y = y_cursor

        # Optional header with search icon
        if header:
            svg_parts.append(render_icon("search", x + 20, current_y + 20, variant.text_primary, 32))
            svg_parts.append(svg_text(
                x + 55, current_y + 30,
                header,
                font_family=theme.heading_font,
                font_size=theme.body_large_size,
                font_weight="700",
                fill=variant.text_primary,
            ))
            # Gold underline
            svg_parts.append(svg_line(
                x + 55, current_y + 40, x + 55 + 400, current_y + 40,
                stroke=variant.accent_gold, stroke_width=2,
            ))
            current_y += 65

        icon_r = 28
        badge_r = theme.number_badge_size // 2
        text_x = x + icon_r * 2 + 25 + badge_r * 2 + 15
        max_text_w = theme.content_width - (text_x - x) - 20

        for i, item in enumerate(items):
            icon_name = item.get("icon", "document")
            title = item.get("title", "")
            desc = item.get("description", "")
            num = i + 1

            # Icon circle
            icon_cx = x + icon_r + 5
            icon_cy = current_y + icon_r + 5

            # Light background circle for icon
            svg_parts.append(svg_circle(icon_cx, icon_cy, icon_r + 4, fill=theme.PINK_BG))
            svg_parts.append(render_icon(icon_name, icon_cx, icon_cy, variant.text_primary, 30))

            # Vertical gold bar
            bar_x = x + icon_r * 2 + 15
            svg_parts.append(svg_rect(bar_x, current_y, 3, icon_r * 2 + 10, fill=variant.accent_gold))

            # Red number badge
            badge_cx = bar_x + 18 + badge_r
            badge_cy = current_y + badge_r + 5
            svg_parts.append(svg_circle(badge_cx, badge_cy, badge_r, fill=variant.accent_red))
            svg_parts.append(svg_text(
                badge_cx, badge_cy + 7,
                str(num),
                font_family=theme.heading_font,
                font_size=22,
                font_weight="700",
                fill="#FFFFFF",
                anchor="middle",
            ))

            # Title (bold)
            title_x = badge_cx + badge_r + 12
            svg_parts.append(svg_text(
                title_x, current_y + 22,
                title,
                font_family=theme.heading_font,
                font_size=theme.numbered_item_title_size,
                font_weight="700",
                fill=variant.text_primary,
            ))

            # Description
            desc_lines = wrap_text(desc, max_text_w, theme.body_font, theme.body_weight, theme.numbered_item_desc_size)
            for j, line in enumerate(desc_lines):
                svg_parts.append(svg_text(
                    title_x, current_y + 52 + j * 34,
                    line,
                    font_family=theme.body_font,
                    font_size=theme.numbered_item_desc_size,
                    font_weight=theme.body_weight,
                    fill=variant.text_secondary,
                ))

            block_h = max(icon_r * 2 + 20, 55 + len(desc_lines) * 34)
            current_y += block_h

            # Dotted divider between items
            if i < len(items) - 1:
                svg_parts.append(svg_line(
                    x + 10, current_y, x + theme.content_width - 10, current_y,
                    stroke=variant.accent_gold, stroke_width=1, stroke_dasharray="4,4",
                ))
                current_y += 15

        return current_y + theme.component_gap
