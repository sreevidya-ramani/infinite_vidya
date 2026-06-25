"""Callout card - gold bordered emphasis card with text."""

from components.base import Component, register, svg_rect, render_multicolor_text


@register("callout_card")
class CalloutCardComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        parts = data.get("parts", [])
        text = data.get("text", "")
        if not parts and not text:
            return y_cursor

        x = theme.content_x
        w = theme.content_width
        padding = theme.card_padding
        inner_x = x + padding
        inner_w = w - padding * 2

        # Measure text height first
        if parts:
            color_map = {"black": variant.text_primary, "red": variant.accent_red, "gold": variant.accent_gold}
            resolved = [{**p, "color": color_map.get(p.get("color", "black"), p.get("color", variant.text_primary))} for p in parts]
            _, text_h = render_multicolor_text(
                resolved, inner_x, y_cursor + padding + 40,
                font_family=theme.heading_font,
                font_size=theme.subtitle_size,
                default_weight=theme.heading_weight,
                max_width=inner_w,
            )
        else:
            text_h = 50

        card_h = text_h + padding * 2 + 10

        # Card border
        svg_parts.append(svg_rect(
            x, y_cursor, w, card_h,
            fill=theme.LIGHT_GOLD_BG,
            rx=theme.card_radius,
            stroke=variant.accent_gold,
            stroke_width=2,
        ))

        # Text
        if parts:
            svg_str, _ = render_multicolor_text(
                resolved, inner_x, y_cursor + padding + 40,
                font_family=theme.heading_font,
                font_size=theme.subtitle_size,
                default_weight=theme.heading_weight,
                max_width=inner_w,
            )
            svg_parts.append(svg_str)
        else:
            from components.base import svg_text
            svg_parts.append(svg_text(
                inner_x, y_cursor + padding + 35,
                text,
                font_family=theme.heading_font,
                font_size=theme.subtitle_size,
                font_weight=theme.heading_weight,
                fill=variant.text_primary,
            ))

        return y_cursor + card_h + theme.component_gap
