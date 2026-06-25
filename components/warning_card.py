"""Warning/reminder card - pink background with icon and text."""

from components.base import Component, register, svg_rect, svg_text, render_multicolor_text, wrap_text
from components.icon_info_card import render_icon


@register("warning_card")
class WarningCardComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        text = data.get("text", "")
        parts = data.get("parts", [])
        icon = data.get("icon", "lightbulb")
        if not text and not parts:
            return y_cursor

        x = theme.content_x
        w = theme.content_width
        padding = theme.card_padding
        icon_r = 28
        text_x = x + padding + icon_r * 2 + 15
        max_text_w = w - padding * 2 - icon_r * 2 - 20
        card_h = 120

        # Card background
        svg_parts.append(svg_rect(
            x, y_cursor, w, card_h,
            fill=theme.PINK_BG,
            rx=theme.card_radius,
            stroke=variant.accent_red,
            stroke_width=1,
        ))

        # Icon circle
        icon_cx = x + padding + icon_r
        icon_cy = y_cursor + card_h // 2
        svg_parts.append(svg_rect(
            icon_cx - icon_r - 2, icon_cy - icon_r - 2,
            (icon_r + 2) * 2, (icon_r + 2) * 2,
            fill=variant.accent_red, rx=icon_r + 2,
        ))
        svg_parts.append(render_icon(icon, icon_cx, icon_cy, "#FFFFFF", 28))

        # Text
        if parts:
            color_map = {"black": variant.text_primary, "red": variant.accent_red, "gold": variant.accent_gold}
            resolved = [{**p, "color": color_map.get(p.get("color", "black"), p.get("color", variant.text_primary))} for p in parts]
            svg_str, _ = render_multicolor_text(
                resolved, text_x, y_cursor + 40,
                font_family=theme.body_font,
                font_size=theme.body_size - 4,
                default_weight=theme.body_weight,
                max_width=max_text_w,
            )
            svg_parts.append(svg_str)
        else:
            lines = wrap_text(text, max_text_w, theme.body_font, theme.body_weight, theme.body_size - 4)
            for j, line in enumerate(lines):
                svg_parts.append(svg_text(
                    text_x, y_cursor + 40 + j * 36,
                    line,
                    font_family=theme.body_font,
                    font_size=theme.body_size - 4,
                    font_weight=theme.body_weight,
                    fill=variant.text_primary,
                ))

        return y_cursor + card_h + theme.component_gap
