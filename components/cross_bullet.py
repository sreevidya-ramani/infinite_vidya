"""Cross bullet component - red X icon with text (supports underline)."""

from components.base import Component, register, svg_text, svg_circle, render_multicolor_text


@register("cross_bullet")
class CrossBulletComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        x = theme.content_x
        icon_r = 22
        text_x = x + icon_r * 2 + 20
        line_height = 65

        for i, item in enumerate(items):
            item_y = y_cursor + i * line_height
            cx = x + icon_r
            cy = item_y + icon_r

            # Red circle background
            svg_parts.append(svg_circle(cx, cy, icon_r, fill=variant.accent_red))
            # X mark
            svg_parts.append(
                f'<g transform="translate({cx},{cy})">'
                f'<line x1="-8" y1="-8" x2="8" y2="8" stroke="white" stroke-width="3" stroke-linecap="round"/>'
                f'<line x1="8" y1="-8" x2="-8" y2="8" stroke="white" stroke-width="3" stroke-linecap="round"/>'
                f'</g>'
            )

            # Text - can be simple string or parts array
            if isinstance(item, str):
                svg_parts.append(svg_text(
                    text_x, item_y + icon_r + 8,
                    item,
                    font_family=theme.body_font,
                    font_size=theme.body_size,
                    font_weight=theme.body_weight,
                    fill=variant.text_primary,
                ))
            elif isinstance(item, dict) and "parts" in item:
                color_map = {
                    "black": variant.text_primary,
                    "red": variant.accent_red,
                    "gold": variant.accent_gold,
                }
                resolved = [{**p, "color": color_map.get(p.get("color", "black"), p.get("color", variant.text_primary))} for p in item["parts"]]
                svg_str, _ = render_multicolor_text(
                    resolved, text_x, item_y + icon_r + 8,
                    font_family=theme.body_font,
                    font_size=theme.body_size,
                    default_weight=theme.body_weight,
                    max_width=theme.content_width - text_x + x,
                )
                svg_parts.append(svg_str)

        total_h = len(items) * line_height
        return y_cursor + total_h + theme.component_gap
