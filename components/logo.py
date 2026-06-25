"""Logo component - renders the Infinite Vidya logo."""

import base64
import os
from components.base import Component, register, svg_text
from config import LOGO_PATH


@register("logo")
class LogoComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        logo_y = theme.logo_y
        logo_h = int(theme.logo_height * 1.5)
        logo_w = int(theme.logo_width * 1.5)
        center_x = theme.base_width // 2
        logo_y = 20
        if os.path.exists(LOGO_PATH):
            with open(LOGO_PATH, "rb") as f:
                logo_b64 = base64.b64encode(f.read()).decode()

            svg_parts.append(
                f'<image x="{center_x - logo_w // 2}" y="{logo_y}" '
                f'width="{logo_w}" height="{logo_h}" '
                f'href="data:image/png;base64,{logo_b64}" '
                f'preserveAspectRatio="xMidYMid meet"/>'
            )
        else:
            # Fallback: render text logo
            svg_parts.append(svg_text(
                center_x, logo_y + logo_h // 2 + 10,
                "INFINITE VIDYA",
                font_family=theme.logo_font,
                font_size=28,
                font_weight=theme.logo_weight,
                fill=variant.accent_gold,
                anchor="middle",
                letter_spacing="6",
            ))
            svg_parts.append(svg_text(
                center_x, logo_y + logo_h // 2 + 38,
                "YOUR NEXT JOB STARTS HERE.",
                font_family=theme.heading_font,
                font_size=12,
                font_weight="500",
                fill=variant.accent_gold,
                anchor="middle",
                letter_spacing="3",
            ))

        return y_cursor
