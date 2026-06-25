"""Stat row component - large highlighted number with label text.

Used on dark hook slides for "6 years of experience", "40+ applications", etc.
"""

from components.base import Component, register, svg_text, svg_line


@register("stat_row")
class StatRowComponent(Component):

    def render(self, svg_parts, theme, variant, y_cursor, data):
        items = data.get("items", [])
        if not items:
            return y_cursor

        from components.base import measure_text

        x = 80

        rows = [
            {"y": 260, "num_size": 220},
            {"y": 600, "num_size": 220},
            {"y": 900, "num_size": 220},
        ]

        for idx, item in enumerate(items):
            if idx >= len(rows):
                break

            row = rows[idx]

            number = str(item.get("number", ""))
            label = item.get("label", "")

            num_size = row["num_size"]
            base_y = row["y"]

            # number
            svg_parts.append(svg_text(
                x,
                base_y,
                number,
                font_family=theme.heading_font,
                font_size=num_size,
                font_weight="800",
                fill=variant.accent_gold,
            ))

            num_w, _ = measure_text(
                number,
                theme.heading_font,
                "800",
                num_size
            )

            label_x = x + num_w - 20

            if idx == 1:
                label_x -= 60      # 40+ applications

            elif idx == 2:
                label_x -= 15      # 0 callbacks

            label_lines = label.split("\n")

            # FIRST ROW special layout
            if idx == 0:
                svg_parts.append(svg_text(
                    label_x,
                    base_y - 95,
                    label_lines[0],
                    font_family=theme.heading_font,
                    font_size=72,
                    font_weight="700",
                    fill=variant.text_primary,
                ))

                if len(label_lines) > 1:
                    svg_parts.append(svg_text(
                        label_x,
                        base_y - 10,
                        label_lines[1],
                        font_family=theme.heading_font,
                        font_size=72,
                        font_weight="700",
                        fill=variant.text_primary,
                    ))

            else:
                svg_parts.append(svg_text(
                    label_x,
                    base_y - 40,
                    label,
                    font_family=theme.heading_font,
                    font_size=72,
                    font_weight="700",
                    fill=variant.text_primary,
                ))

            # divider
            if idx < len(items) - 1:
                divider_y = base_y + 90

                svg_parts.append(svg_line(
                    80,
                    divider_y,
                    780,
                    divider_y,
                    stroke=variant.accent_gold,
                    stroke_width=2,
                ))

        return 1080