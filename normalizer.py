"""Slide JSON normalizer - fixes common schema mismatches from LLM output.

The LLM often generates slightly wrong field names or structures.
This module normalizes the JSON before rendering.
"""

import re
from typing import List


def normalize_slides(data: dict) -> dict:
    """Normalize all slides in a carousel data dict."""
    slides = data.get("slides", [])
    for slide in slides:
        slide["components"] = [
            normalize_component(c) for c in slide.get("components", [])
        ]
    return data


def normalize_component(comp: dict) -> dict:
    """Normalize a single component's schema."""
    ctype = comp.get("type", "")

    # --- icon_info_card: flatten to items array ---
    if ctype == "icon_info_card":
        if "items" not in comp:
            # Agent put icon/text at top level instead of in items array
            if "text" in comp or "icon" in comp:
                comp["items"] = [{
                    "icon": comp.pop("icon", "eye"),
                    "text": comp.pop("text", ""),
                }]

    # --- stat_row: "stats" → "items" ---
    if ctype == "stat_row":
        if "stats" in comp and "items" not in comp:
            comp["items"] = comp.pop("stats")

    # --- cta_card: "title"/"body" → "headline"/"subtext" ---
    if ctype == "cta_card":
        if "title" in comp and "headline" not in comp:
            comp["headline"] = comp.pop("title")
        if "body" in comp and "subtext" not in comp:
            comp["subtext"] = comp.pop("body")

    # --- cta_bar: extract keyword from text ---
    if ctype == "cta_bar":
        text = comp.get("text", "")
        if "keyword" not in comp and text:
            # Try to extract keyword from patterns like "COMMENT X BELOW"
            match = re.search(r'COMMENT\s+(\S+)\s+BELOW', text, re.IGNORECASE)
            if match:
                comp["keyword"] = match.group(1)

    # --- numbered_list: ensure items have required fields ---
    if ctype == "numbered_list":
        items = comp.get("items", [])
        for item in items:
            if isinstance(item, str):
                # Convert string to proper dict
                idx = items.index(item)
                items[idx] = {
                    "icon": "document",
                    "title": item,
                    "description": "",
                }
            elif isinstance(item, dict):
                item.setdefault("icon", "document")
                item.setdefault("title", "")
                item.setdefault("description", "")

    # --- cross_bullet: ensure items format ---
    if ctype == "cross_bullet":
        items = comp.get("items", [])
        # Items can be strings or dicts with parts - both are valid

    # --- checklist: ensure items are strings ---
    if ctype == "checklist":
        items = comp.get("items", [])
        comp["items"] = [
            i if isinstance(i, str) else i.get("text", str(i))
            for i in items
        ]

    # --- title / body_text: ensure parts format ---
    if ctype in ("title", "body_text"):
        # If "text" is provided but no "parts", convert
        if "text" in comp and "parts" not in comp:
            comp["parts"] = [{"text": comp.pop("text"), "color": "black"}]

    # --- warning_card: ensure structure ---
    if ctype == "warning_card":
        if "text" not in comp and "parts" not in comp:
            if "message" in comp:
                comp["text"] = comp.pop("message")

    # --- icon_grid: ensure items have icon and label ---
    if ctype == "icon_grid":
        for item in comp.get("items", []):
            if isinstance(item, dict):
                item.setdefault("icon", "star")
                item.setdefault("label", "")

    # --- footer_text: ensure text field ---
    if ctype == "footer_text":
        comp.setdefault("text", "Used by professionals preparing for their next role.")

    return comp


def validate_slide(slide: dict) -> List[str]:
    """Validate a slide and return list of warnings."""
    warnings = []
    components = slide.get("components", [])
    types = [c.get("type") for c in components]

    # Check for required decorations
    if slide.get("variant") == "light":
        for required in ["logo", "slide_number", "dots"]:
            if required not in types:
                warnings.append(f"Missing {required} on light slide {slide.get('slideNumber')}")

    # Check content density
    content_types = {"title", "body_text", "stat_row", "checklist", "bulletlist",
                     "cross_bullet", "icon_info_card", "numbered_list", "icon_grid",
                     "callout_card", "warning_card", "cta_card", "cta_bar"}
    content_count = sum(1 for t in types if t in content_types)
    if content_count < 2:
        warnings.append(f"Slide {slide.get('slideNumber')} has only {content_count} content component(s) - may look sparse")

    return warnings
