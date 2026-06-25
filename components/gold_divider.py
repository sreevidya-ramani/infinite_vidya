"""Gold divider - horizontal brush stroke line."""

from components.base import Component, register


@register("gold_divider")
class GoldDividerComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        x = theme.content_x
        w = data.get("width", theme.divider_width)

        mid = data.get("layout_y")
        print("DIVIDER LAYOUT Y =", data.get("layout_y"))
        if mid is None:
            pull_up = int(theme.title_size * 1.4)
            mid = y_cursor - pull_up

        svg_parts.append(
            f'<path d="M{x},{mid} '
            f'Q{x + w//4},{mid - 2} {x + w//2},{mid} '
            f'Q{x + 3*w//4},{mid + 2} {x + w},{mid}" '
            f'stroke="{variant.accent_gold}" '
            f'stroke-width="{theme.divider_height}" '
            f'fill="none" stroke-linecap="round"/>'
        )

        return y_cursor + 30
