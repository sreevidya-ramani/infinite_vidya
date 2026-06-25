"""Title component - large heading text with multi-color support."""

from components.base import Component, register, render_multicolor_text


@register("title")
class TitleComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        parts = data.get("parts", [])
        if not parts:
            return y_cursor

        # Map semantic colors to theme colors
        color_map = {
            "black": variant.text_primary,
            "red": variant.accent_red,
            "gold": variant.accent_gold,
            "green": variant.accent_green,
            "white": "#FFFFFF",
        }

        resolved_parts = []
        for p in parts:
            color = p.get("color", "black")
            resolved_parts.append({
                **p,
                "color": color_map.get(color, color),
            })

        title_y = data.get("layout_y", y_cursor)

        svg_str, height = render_multicolor_text(
            resolved_parts,
            x=theme.content_x,
            y=title_y,
            font_family=theme.heading_font,
            font_size=theme.title_size,
            default_weight=theme.heading_weight,
            max_width=theme.content_width,
        )

        svg_parts.append(svg_str)
        return title_y + height + theme.component_gap
