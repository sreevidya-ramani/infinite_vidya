"""Bullet list component - vertical list with gold bullets."""

from components.base import Component, register, svg_text, svg_circle


@register("bulletlist")
class BulletListComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        x = theme.content_x
        bullet_r = 6
        text_x = x + 25
        line_height = 50

        for i, item in enumerate(items):
            item_y = y_cursor + i * line_height
            svg_parts.append(svg_circle(x + bullet_r, item_y + 5, bullet_r,
                                        fill=variant.text_primary))
            svg_parts.append(svg_text(
                text_x, item_y + 12,
                item,
                font_family=theme.body_font,
                font_size=theme.body_size,
                font_weight=theme.body_weight,
                fill=variant.text_primary,
            ))

        total_h = len(items) * line_height
        return y_cursor + total_h + theme.component_gap
