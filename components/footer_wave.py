"""Footer wave component - dramatic gold light streaks at bottom.

Renders multiple sweeping gold curves with glow effects to create
luminous light streaks across the bottom third of dark slides.
"""

from components.base import Component, register


@register("footer_wave")
class FooterWaveComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        w = theme.base_width
        h = theme.base_height

        colors = variant.wave_colors
        if len(colors) < 3:
            colors = [variant.accent_gold, variant.accent_gold, variant.accent_gold]

        # --- Defs: Gaussian blur for glow effect ---
        svg_parts.append(
            '<defs>'
            '<filter id="glow_soft" x="-50%" y="-50%" width="200%" height="200%">'
            '<feGaussianBlur stdDeviation="18" result="blur"/>'
            '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
            '</filter>'
            '<filter id="glow_wide" x="-50%" y="-50%" width="200%" height="200%">'
            '<feGaussianBlur stdDeviation="35" result="blur"/>'
            '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
            '</filter>'
            '</defs>'
        )

        # --- Layer 1: Wide ambient glow (very soft, wide area) ---
        # Sweeps from bottom-right corner upward-left
        svg_parts.append(
            f'<path d="M{w * 0.3},{h} '
            f'Q{w * 0.5},{h - 280} {w * 0.7},{h - 200} '
            f'T{w},{h - 320} '
            f'L{w},{h} Z" '
            f'fill="{colors[2]}" opacity="0.08" filter="url(#glow_wide)"/>'
        )

        # --- Layer 2: Mid-level glow fills ---
        svg_parts.append(
            f'<path d="M{w * 0.15},{h} '
            f'Q{w * 0.4},{h - 220} {w * 0.65},{h - 160} '
            f'T{w},{h - 250} '
            f'L{w},{h} Z" '
            f'fill="{colors[1]}" opacity="0.10" filter="url(#glow_soft)"/>'
        )

        svg_parts.append(
            f'<path d="M{w * 0.35},{h} '
            f'Q{w * 0.55},{h - 180} {w * 0.75},{h - 120} '
            f'T{w},{h - 200} '
            f'L{w},{h} Z" '
            f'fill="{colors[0]}" opacity="0.12" filter="url(#glow_soft)"/>'
        )

        # --- Layer 3: Bright sweeping streak lines (the visible strands) ---
        streaks = [
            (h - 70, -240, -380, 8.0, 0.75),
            (h - 40, -180, -300, 6.0, 0.60),
            (h - 100, -260, -420, 5.0, 0.55),
        ]

        for start_y, ctrl_off, end_off, sw, opacity in streaks:
            # Each streak curves from left-center to bottom-right
            svg_parts.append(
                f'<path d="M{w * 0.05},{start_y} '
                f'C{w * 0.25},{start_y + ctrl_off * 0.3} '
                f'{w * 0.55},{start_y + ctrl_off * 0.7} '
                f'{w * 0.85},{start_y + ctrl_off * 0.4} '
                f'S{w},{start_y + end_off * 0.2} {w + 20},{start_y + end_off * 0.15}" '
                f'stroke="{colors[0]}" stroke-width="{sw}" fill="none" '
                f'opacity="{opacity}" stroke-linecap="round" filter="url(#glow_soft)"/>'
            )

        # --- Layer 4: Bright highlight streaks (thinner, more intense) ---
        highlights = [
            (h - 60, -180, 3.0, 0.9),
            (h - 90, -240, 2.5, 0.75),
        ]

        for start_y, ctrl_off, sw, opacity in highlights:
            svg_parts.append(
                f'<path d="M{w * 0.2},{start_y} '
                f'Q{w * 0.5},{start_y + ctrl_off * 0.6} '
                f'{w * 0.8},{start_y + ctrl_off * 0.3} '
                f'T{w + 10},{start_y + ctrl_off * 0.15}" '
                f'stroke="#F0D060" stroke-width="{sw}" fill="none" '
                f'opacity="{opacity}" stroke-linecap="round"/>'
            )

        # --- Layer 5: Bottom-edge bright wash ---
        svg_parts.append(
            f'<path d="M{w * 0.4},{h} '
            f'Q{w * 0.6},{h - 100} {w * 0.8},{h - 60} '
            f'T{w},{h - 80} '
            f'L{w},{h} Z" '
            f'fill="{colors[0]}" opacity="0.30" filter="url(#glow_soft)"/>'
        )

        return y_cursor  # Wave doesn't affect content cursor
