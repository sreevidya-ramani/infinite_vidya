"""Body text component - paragraph text with optional multi-color parts."""

from components.base import Component, register, svg_text, render_multicolor_text, wrap_text


@register("body_text")
class BodyTextComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        parts = data.get("parts", [])
        text = data.get("text", "")

        if parts:
            color_map = {
                "black": variant.text_primary,
                "red": variant.accent_red,
                "gold": variant.accent_gold,
                "green": variant.accent_green,
                "white": "#FFFFFF",
            }
            resolved = [{**p, "color": color_map.get(p.get("color", "black"), p.get("color", variant.text_primary))} for p in parts]
            svg_str, height = render_multicolor_text(
                resolved,
                x=theme.content_x,
                y=y_cursor,
                font_family=theme.body_font,
                font_size=theme.body_large_size,
                default_weight=theme.body_weight,
                max_width=theme.content_width,
            )
            svg_parts.append(svg_str)
            return y_cursor + height + theme.component_gap
        elif text:
            lines = wrap_text(text, theme.content_width, theme.body_font, theme.body_weight, theme.body_large_size)
            for i, line in enumerate(lines):
                svg_parts.append(svg_text(
                    theme.content_x, y_cursor + i * 48,
                    line,
                    font_family=theme.body_font,
                    font_size=theme.body_large_size,
                    font_weight=theme.body_weight,
                    fill=variant.text_primary,
                ))
            return y_cursor + len(lines) * 48 + theme.component_gap

        return y_cursor
