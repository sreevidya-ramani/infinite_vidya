"""Growth icon component - decorative upward trend arrow."""

from components.base import Component, register


@register("growth_icon")
class GrowthIconComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        x = theme.base_width - 120
        y = theme.wave_y - 40

        svg_parts.append(
            f'<g transform="translate({x},{y})" opacity="0.3">'
            f'<path d="M0,40 L15,25 L30,30 L45,10 L60,15 L75,0" '
            f'stroke="{variant.accent_gold}" stroke-width="3" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M65,-5 L75,0 L70,10" '
            f'stroke="{variant.accent_gold}" stroke-width="3" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'</g>'
        )

        return y_cursor
