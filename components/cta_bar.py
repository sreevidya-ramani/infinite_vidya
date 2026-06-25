"""CTA bar component - full-width black banner with action text."""

from components.base import Component, register, svg_rect, svg_text


@register("cta_bar")
class CTABarComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        text = data.get("text", "")
        subtext = data.get("subtext", "")
        keyword = data.get("keyword", "")
        if not text:
            return y_cursor

        x = theme.content_x - 10
        w = theme.content_width + 20
        h = theme.cta_bar_height

        # Black bar
        svg_parts.append(svg_rect(x, y_cursor, w, h, fill="#111111", rx=12))

        center_x = theme.base_width // 2

        # Spark decorations
        for dx, dy in [(-w // 2 + 30, -10), (-w // 2 + 25, 10), (w // 2 - 30, -10), (w // 2 - 25, 10)]:
            sx = center_x + dx
            sy = y_cursor + h // 2 + dy
            svg_parts.append(
                f'<line x1="{sx}" y1="{sy}" x2="{sx + 8}" y2="{sy - 5}" '
                f'stroke="{variant.accent_gold}" stroke-width="2" stroke-linecap="round"/>'
            )

        if keyword:
            # Render: "COMMENT [keyword] BELOW" with keyword in a gold badge
            from components.base import measure_text
            prefix = text.split(keyword)[0] if keyword in text else text
            suffix = text.split(keyword)[1] if keyword in text else ""

            pw, _ = measure_text(prefix, theme.heading_font, theme.heading_weight, theme.cta_subtext_size + 4)
            kw, _ = measure_text(keyword, theme.heading_font, theme.heading_weight, theme.cta_subtext_size + 4)

            total_w = pw + kw + 20  # 20 for badge padding
            if suffix:
                sw, _ = measure_text(suffix, theme.heading_font, theme.heading_weight, theme.cta_subtext_size + 4)
                total_w += sw

            start_x = center_x - total_w // 2
            text_y = y_cursor + h // 2 + 8 - (12 if subtext else 0)

            svg_parts.append(svg_text(
                start_x, text_y, prefix.strip(),
                font_family=theme.heading_font,
                font_size=theme.cta_subtext_size + 4,
                font_weight=theme.heading_weight,
                fill="#FFFFFF",
            ))

            # Keyword badge
            badge_x = start_x + pw
            svg_parts.append(svg_rect(
                badge_x - 5, text_y - 28, kw + 14, 36,
                fill=variant.accent_gold, rx=6,
            ))
            svg_parts.append(svg_text(
                badge_x + 2, text_y, keyword,
                font_family=theme.heading_font,
                font_size=theme.cta_subtext_size + 4,
                font_weight=theme.heading_weight,
                fill="#111111",
            ))

            if suffix:
                svg_parts.append(svg_text(
                    badge_x + kw + 14, text_y, suffix.strip(),
                    font_family=theme.heading_font,
                    font_size=theme.cta_subtext_size + 4,
                    font_weight=theme.heading_weight,
                    fill="#FFFFFF",
                ))
        else:
            svg_parts.append(svg_text(
                center_x, y_cursor + h // 2 + 8 - (12 if subtext else 0),
                text,
                font_family=theme.heading_font,
                font_size=theme.cta_subtext_size + 4,
                font_weight=theme.heading_weight,
                fill="#FFFFFF",
                anchor="middle",
            ))

        if subtext:
            svg_parts.append(svg_text(
                center_x, y_cursor + h // 2 + 30,
                subtext,
                font_family=theme.heading_font,
                font_size=theme.small_size,
                font_weight="600",
                fill=variant.accent_gold,
                anchor="middle",
            ))

        return y_cursor + h + theme.component_gap
