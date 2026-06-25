"""Bottom callout component - circle arrow icon + gold vertical bar + styled text.

Used for the "What was wrong?" hook at the bottom of dark hook slides.
Positioned absolutely above the footer wave area.
"""

from components.base import Component, register, escape_xml


@register("bottom_callout")
class BottomCalloutComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        text = data.get("text", "What was wrong?")
        x = theme.content_x
        # Position above the footer wave area
        base_y = data.get("layout_y", 1085)

        gold = variant.accent_gold
        white = variant.text_primary

        # --- Circle arrow icon ---
        circle_cx = x + 30
        circle_cy = base_y - 8
        circle_r = 28

        # Circle outline
        svg_parts.append(
            f'<circle cx="{circle_cx}" cy="{circle_cy}" r="{circle_r}" '
            f'stroke="{gold}" stroke-width="2.5" fill="none"/>'
        )

        # Arrow inside circle (pointing right)
        arrow_x = circle_cx - 8
        arrow_y = circle_cy
        svg_parts.append(
            f'<path d="M{arrow_x},{arrow_y} L{arrow_x + 18},{arrow_y} '
            f'M{arrow_x + 12},{arrow_y - 7} L{arrow_x + 18},{arrow_y} L{arrow_x + 12},{arrow_y + 7}" '
            f'stroke="{gold}" stroke-width="2.5" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

        # --- Gold vertical bar separator ---
        bar_x = x + 75
        bar_top = base_y - 22
        bar_bottom = base_y + 22
        svg_parts.append(
            f'<line x1="{bar_x}" y1="{bar_top}" x2="{bar_x}" y2="{bar_bottom}" '
            f'stroke="{gold}" stroke-width="3" stroke-linecap="round"/>'
        )

        # --- Bold text ---
        text_x = bar_x + 20
        text_y = base_y + 7  # baseline offset for vertical centering

        # Escape XML characters in text
        safe_text = escape_xml(text)

        svg_parts.append(
            f'<text x="{text_x}" y="{text_y}" '
            f'font-family="{theme.heading_font}" font-size="56" '
            f'font-weight="700" font-style="italic" '
            f'fill="{white}" text-anchor="start" dominant-baseline="auto">'
            f'{safe_text}</text>'
        )

        return y_cursor  # Fixed component, doesn't affect flow
