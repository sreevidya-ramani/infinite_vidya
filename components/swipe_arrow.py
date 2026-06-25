"""Swipe arrow component - stylized gold arrow indicator at bottom-right.

Renders a bold, swooping arrow with a curved tail instead of plain text.
"""

from components.base import Component, register


@register("swipe_arrow")
class SwipeArrowComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        # Position in the bottom-right area
        # Position
        cx = data.get("layout_x", theme.base_width - 120)
        cy = data.get("layout_y", theme.swipe_y + 10)

        gold = variant.accent_gold

        # --- Swooping curved arrow ---
        # The arrow has a curved body that swoops upward then curves right
        # and ends with a triangular arrowhead

        # Arrow body: curved path swooping from left to right
        svg_parts.append(
            f'<path d="'
            f'M{cx - 50},{cy + 5} '           # start left
            f'C{cx - 30},{cy - 20} '           # control 1: pull up
            f'{cx + 5},{cy - 25} '             # control 2: top of curve
            f'{cx + 35},{cy - 5}" '            # end: right side
            f'stroke="{gold}" stroke-width="4" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

        # Arrowhead: triangular tip pointing right
        svg_parts.append(
            f'<path d="'
            f'M{cx + 25},{cy - 15} '           # top of arrowhead
            f'L{cx + 42},{cy - 5} '            # tip (right)
            f'L{cx + 25},{cy + 5}" '           # bottom of arrowhead
            f'stroke="{gold}" stroke-width="3.5" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

        return y_cursor
