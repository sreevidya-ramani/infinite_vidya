"""SVG renderer - converts slide JSON to SVG using component registry.

Deterministic rendering engine. Theme owns all visual decisions.
"""

from typing import Optional
from theme import InfiniteVidyaTheme
from components import COMPONENTS
from layouts import (
    HOOK_LAYOUT,
    CONTENT_LAYOUT,
    RESULTS_LAYOUT,
    CTA_LAYOUT,
)

FIXED_TYPES = {
    "logo",
    "slide_number",
    "dots",
    "footer_wave",
    "swipe_arrow",
    "growth_icon",
    "bottom_callout",
}

STATIC_CONTENT_COMPONENTS = {
    "title",
    "gold_divider",
}

def _measure_flow_height(slide_data, theme, variant):
    y_cursor = theme.content_y_start
    dummy_parts = []
    count = 0

    for comp_data in slide_data.get("components", []):
        comp_type = comp_data.get("type", "")

        if comp_type in FIXED_TYPES:
            continue

        comp_class = COMPONENTS.get(comp_type)

        if comp_class:
            merged = {
                **comp_data,
                "slideNumber": slide_data.get("slideNumber", "")
            }

            if comp_type == "title":
                    merged["layout_y"] = CONTENT_LAYOUT["title"]["y_start"]

            elif comp_type == "gold_divider":
                    merged["layout_y"] = CONTENT_LAYOUT["divider"]["y"]
                    
            y_cursor = comp_class().render(
                dummy_parts,
                theme,
                variant,
                y_cursor,
                merged,
            )

            count += 1

    return y_cursor - theme.content_y_start, count


def render_content_components(
    svg_parts,
    slide_data,
    theme,
    variant,
    extra_gap=0,
):
    y_cursor = CONTENT_LAYOUT["content"]["y_start"]
    components_data = slide_data.get("components", [])

    # Fixed components
    for comp_data in components_data:
        comp_type = comp_data.get("type", "")

        if comp_type in FIXED_TYPES or comp_type in STATIC_CONTENT_COMPONENTS:
            comp_class = COMPONENTS.get(comp_type)

            if comp_class:
                merged = {
                    **comp_data,
                    "slideNumber": slide_data.get("slideNumber", "")
                }

                if comp_type == "title":
                    merged["layout_y"] = CONTENT_LAYOUT["title"]["y_start"]

                elif comp_type == "gold_divider":
                    merged["layout_y"] = CONTENT_LAYOUT["divider"]["y"]
                
                y_cursor = comp_class().render(
                    svg_parts,
                    theme,
                    variant,
                    y_cursor,
                    merged,
                )

    flow_types = [
        c.get("type", "")
        for c in components_data
        if c.get("type", "") not in FIXED_TYPES
    ]

    flow_idx = 0

    for comp_data in components_data:
        comp_type = comp_data.get("type", "")

        if comp_type in FIXED_TYPES or comp_type in STATIC_CONTENT_COMPONENTS:
            continue

        comp_class = COMPONENTS.get(comp_type)

        if comp_class:
            merged = {
                **comp_data,
                "slideNumber": slide_data.get("slideNumber", "")
            }

            
            y_cursor = comp_class().render(
                svg_parts,
                theme,
                variant,
                y_cursor,
                merged,
            )

            next_type = (
                flow_types[flow_idx + 1]
                if flow_idx + 1 < len(flow_types)
                else ""
            )

            if (
                next_type != "gold_divider"
                and comp_type != "gold_divider"
            ):
                y_cursor += extra_gap

            flow_idx += 1

        else:
            print(
                f"Warning: Unknown component type '{comp_type}'"
            )
            flow_idx += 1


def render_hook_components(
    svg_parts,
    slide_data,
    theme,
    variant,
):
    components_data = slide_data.get("components", [])

    for comp_data in components_data:

        comp_type = comp_data.get("type", "")

        comp_class = COMPONENTS.get(comp_type)

        if not comp_class:
            continue

        merged = {
            **comp_data,
            "slideNumber": slide_data.get("slideNumber", "")
        }

        #
        # HOOK slides do NOT use content_y_start
        #
        if comp_type == "logo":
            merged["layout_y"] = HOOK_LAYOUT["logo_y"]

        elif comp_type == "stat_row":
            merged["layout_y"] = HOOK_LAYOUT["stats_start_y"]

        elif comp_type == "bottom_callout":
            merged["layout_y"] = HOOK_LAYOUT["callout_y"]

        elif comp_type == "swipe_arrow":
            merged["layout_x"] = HOOK_LAYOUT["swipe_x"]
            merged["layout_y"] = HOOK_LAYOUT["swipe_y"]

        comp_class().render(
            svg_parts,
            theme,
            variant,
            0,
            merged,
        )


def render_results_components(
    svg_parts,
    slide_data,
    theme,
    variant,
):
    render_content_components(
        svg_parts,
        slide_data,
        theme,
        variant,
        extra_gap=0,
    )


def render_cta_components(
    svg_parts,
    slide_data,
    theme,
    variant,
):
    render_content_components(
        svg_parts,
        slide_data,
        theme,
        variant,
        extra_gap=0,
    )


def render_slide_svg(
    slide_data: dict,
    theme: Optional[InfiniteVidyaTheme] = None,
    width: int = 1080,
    height: int = 1350,
) -> str:

    if theme is None:
        theme = InfiniteVidyaTheme()

    theme = theme.scale_all(width, height)

    variant_name = slide_data.get("variant", "light")
    variant = theme.get_variant(variant_name)

    slide_type = slide_data.get("slide_type", "content")

    print(
        f"Rendering slide "
        f"{slide_data.get('slideNumber')} "
        f"as {slide_type}"
    )

    extra_gap = 0

    if slide_type == "content":
        content_height, flow_count = _measure_flow_height(
            slide_data,
            theme,
            variant,
        )

        available_height = (
            theme.wave_y
            - theme.content_y_start
            - 40
        )

        if (
            flow_count > 1
            and content_height < available_height * 0.85
        ):
            remaining = (
                available_height
                - content_height
            )

            extra_gap = (
                remaining // (flow_count - 1)
            )

            max_gap = min(
                200,
                remaining // max(flow_count - 1, 1)
            )

            extra_gap = min(
                extra_gap,
                max_gap,
            )

    svg_parts = []

    svg_parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
    )

    svg_parts.append(
        f'<rect width="{width}" height="{height}" '
        f'fill="{variant.background}"/>'
    )

    if slide_type == "hook":

        render_hook_components(
            svg_parts,
            slide_data,
            theme,
            variant,
        )

    elif slide_type == "results":

        render_results_components(
            svg_parts,
            slide_data,
            theme,
            variant,
        )

    elif slide_type == "cta":

        render_cta_components(
            svg_parts,
            slide_data,
            theme,
            variant,
        )

    else:

        render_content_components(
            svg_parts,
            slide_data,
            theme,
            variant,
            extra_gap,
        )

    svg_parts.append("</svg>")

    return "\n".join(svg_parts)


def render_all_slides(
    slides,
    theme=None,
    width=1080,
    height=1350,
):
    return [
        render_slide_svg(
            slide,
            theme,
            width,
            height,
        )
        for slide in slides
    ]