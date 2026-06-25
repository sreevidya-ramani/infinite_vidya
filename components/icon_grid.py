"""Icon grid component - horizontal row of icon + label cards."""

from components.base import Component, register, svg_circle, svg_text, svg_rect, svg_line, wrap_text
from components.icon_info_card import render_icon


@register("icon_grid")
class IconGridComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        count = len(items)
        total_w = theme.content_width
        x_start = theme.content_x
        col_w = total_w // count
        icon_r = theme.icon_grid_icon_size // 2

        for i, item in enumerate(items):
            icon_name = item.get("icon", "star")
            label = item.get("label", "")

            cx = x_start + i * col_w + col_w // 2
            cy = y_cursor + icon_r

            # Background circle
            svg_parts.append(svg_circle(cx, cy, icon_r + 5, fill=theme.LIGHT_GOLD_BG))
            # Icon
            svg_parts.append(render_icon(icon_name, cx, cy, variant.text_primary, icon_r))

            # Label text (wrapped)
            lines = wrap_text(label, col_w - 20, theme.body_font, "600", theme.small_size)
            for j, line in enumerate(lines):
                svg_parts.append(svg_text(
                    cx, y_cursor + icon_r * 2 + 30 + j * 28,
                    line,
                    font_family=theme.body_font,
                    font_size=theme.small_size,
                    font_weight="600",
                    fill=variant.text_primary,
                    anchor="middle",
                ))

            # Vertical divider between items
            if i < count - 1:
                div_x = x_start + (i + 1) * col_w
                svg_parts.append(svg_line(
                    div_x, y_cursor, div_x, y_cursor + icon_r * 2 + 60,
                    stroke=variant.accent_gold, stroke_width=1,
                ))

        total_h = icon_r * 2 + 70
        return y_cursor + total_h + theme.component_gap
