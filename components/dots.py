"""Decorative dots grid - top-right corner."""

from components.base import Component, register, svg_circle


@register("dots")
class DotsComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        start_x = theme.dots_x
        start_y = theme.dots_y
        spacing = theme.dots_spacing
        r = theme.dots_radius

        for row in range(theme.dots_rows):
            for col in range(theme.dots_cols):
                cx = start_x + col * spacing
                cy = start_y + row * spacing
                svg_parts.append(svg_circle(cx, cy, r, fill=variant.accent_gold))

        return y_cursor
