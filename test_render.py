"""Test rendering with sample slide data matching the reference images."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from theme import InfiniteVidyaTheme
from renderer.svg_renderer import render_slide_svg
from renderer.png_exporter import svg_to_png
from renderer.pdf_assembler import assemble_pdf

# Import components to trigger registration
import components

OUTPUT = "output"
os.makedirs(OUTPUT, exist_ok=True)

# --- Sample slides matching the reference images ---

# Slide 1: Hook (Dark variant) - matches image 1
slide1 = {
    "slideNumber": 1,
    "variant": "dark",
    "components": [
        {"type": "logo"},
        {"type": "footer_wave"},
        {"type": "stat_row", "items": [
            {"number": "6", "label": "years\nof experience."},
            {"number": "40+", "label": "applications."},
            {"number": "0", "label": "callbacks."},
        ]},
    ]
}

# Slide 2: Context (Light) - matches image 7
slide2 = {
    "slideNumber": 2,
    "variant": "light",
    "components": [
        {"type": "logo"},
        {"type": "slide_number"},
        {"type": "dots"},
        {"type": "title", "parts": [
            {"text": "He was ", "color": "black"},
            {"text": "not", "color": "black", "underline": True, "underline_color": "#D89B00"},
            {"text": " underqualified.", "color": "black"},
        ]},
        {"type": "gold_divider"},
        {"type": "title", "parts": [
            {"text": "He was ", "color": "black"},
            {"text": "not", "color": "black", "underline": True, "underline_color": "#D89B00"},
            {"text": " a bad candidate.", "color": "black"},
        ]},
        {"type": "gold_divider"},
        {"type": "icon_grid", "items": [
            {"icon": "briefcase", "label": "He had good\nexperience."},
            {"icon": "building", "label": "Good\ncompanies."},
            {"icon": "star", "label": "Solid\nprojects."},
        ]},
        {"type": "callout_card", "parts": [
            {"text": "His resume just ", "color": "black"},
            {"text": "never had a chance.", "color": "red", "underline": True, "underline_color": "#D89B00"},
        ]},
        {"type": "footer_wave"},
        {"type": "swipe_arrow"},
    ]
}

# Slide 5: Discovery - matches uploaded image (identity headline)
slide5 = {
    "slideNumber": 5,
    "variant": "light",
    "components": [
        {"type": "logo"},
        {"type": "slide_number"},
        {"type": "dots"},
        {"type": "title", "parts": [
            {"text": "It is called an ", "color": "black"},
            {"text": "Identity Headline.", "color": "red"},
        ]},
        {"type": "gold_divider"},
        {"type": "cross_bullet", "items": [
            "It is not your job title.",
            "It is not \"Experienced Professional.\"",
        ]},
        {"type": "icon_info_card", "items": [
            {
                "icon": "target",
                "text": "It is the one line that tells a recruiter in 3 seconds whether you are relevant to their role.",
            },
            {
                "icon": "warning",
                "text": "If it is wrong \u2013 or missing \u2013 they move on.",
            },
        ]},
        {"type": "footer_wave"},
        {"type": "swipe_arrow"},
    ]
}

# Slide 10: CTA - matches image 2
slide10 = {
    "slideNumber": 10,
    "variant": "light",
    "components": [
        {"type": "logo"},
        {"type": "slide_number"},
        {"type": "dots"},
        {"type": "title", "parts": [
            {"text": "Before you apply again...", "color": "gold"},
        ]},
        {"type": "body_text", "parts": [
            {"text": "Want to know if your resume has the ", "color": "black"},
            {"text": "same problems?", "color": "red"},
        ]},
        {"type": "cta_card", "headline": "FREE ATS", "subtext": "RESUME CHECKLIST"},
        {"type": "checklist", "items": [
            "25 yes/no questions",
            "Takes about 2 minutes to complete",
            "Find out what's costing you interviews",
        ]},
        {"type": "cta_bar", "text": "COMMENT ATS BELOW", "keyword": "ATS", "subtext": "AND WE'LL SEND IT TO YOU"},
        {"type": "footer_text", "text": "Used by professionals preparing for their next role."},
        {"type": "footer_wave"},
    ]
}

# Render all test slides
test_slides = [slide1, slide2, slide5, slide10]
theme = InfiniteVidyaTheme()
png_paths = []

for slide in test_slides:
    num = slide["slideNumber"]
    print(f"Rendering slide {num}...")

    svg_str = render_slide_svg(slide, theme, 1080, 1350)

    svg_path = os.path.join(OUTPUT, f"slide{num}.svg")
    png_path = os.path.join(OUTPUT, f"slide{num}.png")

    with open(svg_path, "w") as f:
        f.write(svg_str)

    svg_to_png(svg_str, png_path, 1080, 1350)
    png_paths.append(png_path)
    print(f"  -> {png_path}")

# Assemble PDF
pdf_path = os.path.join(OUTPUT, "carousel.pdf")
assemble_pdf(png_paths, pdf_path, 1080, 1350)
print(f"\nPDF: {pdf_path}")

# Save slides JSON
slides_json = {"slides": test_slides}
with open(os.path.join(OUTPUT, "slides.json"), "w") as f:
    json.dump(slides_json, f, indent=2)

print("\nDone! Check output/ directory.")
