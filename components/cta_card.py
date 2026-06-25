"""CTA card component - black background card with gold/white headline."""

from components.base import Component, register, svg_rect, svg_text, wrap_text, measure_text


@register("cta_card")
class CTACardComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        headline = data.get("headline", "")
        subtext = data.get("subtext", "")
        if not headline:
            return y_cursor

        x = theme.content_x
        w = theme.content_width
        padding = 30
        center_x = x + w // 2
        inner_w = w - padding * 2

        # Wrap headline and subtext
        h_font_size = theme.cta_headline_size
        h_lines = wrap_text(headline, inner_w, theme.heading_font, theme.heading_weight, h_font_size)
        s_lines = wrap_text(subtext, inner_w, theme.heading_font, "700", theme.cta_subtext_size) if subtext else []

        h_line_h = int(h_font_size * 1.25)
        s_line_h = int(theme.cta_subtext_size * 1.3)
        total_text_h = len(h_lines) * h_line_h + len(s_lines) * s_line_h + (15 if s_lines else 0)
        card_h = max(theme.cta_card_height, total_text_h + padding * 2)

        # Black card with gold border
        svg_parts.append(svg_rect(
            x, y_cursor, w, card_h,
            fill="#111111", rx=theme.card_radius,
            stroke=variant.accent_gold, stroke_width=3,
        ))

        # Headline lines (gold, centered)
        text_start_y = y_cursor + (card_h - total_text_h) // 2
        for i, line in enumerate(h_lines):
            svg_parts.append(svg_text(
                center_x, text_start_y + i * h_line_h + h_font_size,
                line,
                font_family=theme.heading_font,
                font_size=h_font_size,
                font_weight=theme.heading_weight,
                fill=variant.accent_gold,
                anchor="middle",
            ))

        # Subtext lines (white, centered)
        sub_y = text_start_y + len(h_lines) * h_line_h + 15
        for i, line in enumerate(s_lines):
            svg_parts.append(svg_text(
                center_x, sub_y + i * s_line_h + theme.cta_subtext_size,
                line,
                font_family=theme.heading_font,
                font_size=theme.cta_subtext_size,
                font_weight="700",
                fill="#FFFFFF",
                anchor="middle",
            ))

        return y_cursor + card_h + theme.component_gap
