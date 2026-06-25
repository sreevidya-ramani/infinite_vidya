"""Checklist component - green check icons with dividers."""

from components.base import (
    Component, register, svg_text, svg_line, svg_circle, escape_xml,
    measure_text, wrap_text,
)


@register("checklist")
class ChecklistComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        x = theme.content_x
        icon_r = theme.checklist_icon_size // 2
        text_x = x + theme.checklist_icon_size + 20
        item_height = 60
        max_text_w = theme.content_width - theme.checklist_icon_size - 30

        for i, item in enumerate(items):
            item_y = y_cursor + i * item_height

            # Green circle with checkmark
            cx = x + icon_r
            cy = item_y + icon_r
            svg_parts.append(svg_circle(cx, cy, icon_r, fill="none",
                                        stroke=variant.accent_green, stroke_width=3))
            # Checkmark path
            svg_parts.append(
                f'<path d="M{cx - 8},{cy} L{cx - 2},{cy + 7} L{cx + 10},{cy - 7}" '
                f'stroke="{variant.accent_green}" stroke-width="3" fill="none" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )

            # Item text
            svg_parts.append(svg_text(
                text_x, item_y + icon_r + 8,
                item,
                font_family=theme.body_font,
                font_size=theme.body_size,
                font_weight=theme.body_weight,
                fill=variant.text_primary,
            ))

            # Divider line (not after last item)
            if i < len(items) - 1:
                div_y = item_y + item_height - 5
                svg_parts.append(svg_line(
                    x, div_y, x + theme.content_width, div_y,
                    stroke=variant.divider, stroke_width=1, stroke_dasharray="4,4",
                ))

        total_h = len(items) * item_height
        return y_cursor + total_h + theme.component_gap
