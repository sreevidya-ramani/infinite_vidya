"""Slide number tab component - top-left gold tab."""

from components.base import Component, register, svg_rect, svg_text


@register("slide_number")
class SlideNumberComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        num = data.get("slideNumber", "")
        if not num:
            return y_cursor

        w = theme.slide_num_width
        h = theme.slide_num_height

        # Gold tab background with bottom-right radius
        svg_parts.append(
            f'<path d="M0,0 L{w},0 L{w},{h - 15} Q{w},{h} {w - 15},{h} L0,{h} Z" '
            f'fill="{variant.accent_gold}"/>'
        )

        # Number text
        svg_parts.append(svg_text(
            w // 2, h // 2 + 14,
            str(num),
            font_family=theme.heading_font,
            font_size=theme.slide_number_size,
            font_weight=theme.heading_weight,
            fill="#FFFFFF",
            anchor="middle",
        ))

        return y_cursor
