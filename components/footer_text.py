"""Footer text component - small note at bottom."""

from components.base import Component, register, svg_text, svg_circle
from components.icon_info_card import render_icon


@register("footer_text")
class FooterTextComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        text = data.get("text", "Used by professionals preparing for their next role.")
        icon = data.get("icon", "person")
        center_x = theme.base_width // 2

        # Icon
        icon_r = 22
        svg_parts.append(svg_circle(center_x - 150, y_cursor + icon_r, icon_r, fill="none",
                                     stroke=variant.accent_green, stroke_width=2))
        svg_parts.append(render_icon(icon, center_x - 150, y_cursor + icon_r, variant.accent_green, 20))

        # Text
        svg_parts.append(svg_text(
            center_x - 120, y_cursor + 20,
            text,
            font_family=theme.body_font,
            font_size=theme.caption_size,
            font_weight=theme.body_weight,
            fill=variant.text_secondary,
        ))

        return y_cursor + 55
