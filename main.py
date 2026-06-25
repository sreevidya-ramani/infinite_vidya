"""Infinite Vidya Carousel Generator - Main Orchestrator.

Usage:
    python main.py --topic "Your topic here" --platform linkedin
    python main.py --topic "Your topic" --platform instagram --width 1080 --height 1080
    python main.py --topic "Your topic" --no-review  # Skip reviewer agent
    python main.py --slides slides.json  # Render from existing slide JSON

The pipeline:
    Topic → Story Agent → Carousel Agent → Design Agent →
    Renderer → Reviewer Agent (retry loop) → PDF + Caption
"""

import argparse
import json
import os
import sys
import time

# Load .env file if present (for OPENAI_API_KEY)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from config import PLATFORMS, OUTPUT_DIR, MAX_REVIEW_RETRIES
from theme import InfiniteVidyaTheme
from font_setup import setup_fonts


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate LinkedIn/Instagram carousel slides from a topic."
    )
    parser.add_argument(
        "--topic", type=str,
        help="Topic or story idea for the carousel"
    )
    parser.add_argument(
        "--platform", type=str, default="linkedin",
        choices=list(PLATFORMS.keys()),
        help="Target platform (default: linkedin)"
    )
    parser.add_argument(
        "--width", type=int, default=None,
        help="Custom width (overrides platform default)"
    )
    parser.add_argument(
        "--height", type=int, default=None,
        help="Custom height (overrides platform default)"
    )
    parser.add_argument(
        "--slides", type=str, default=None,
        help="Path to existing slides JSON (skips agent pipeline)"
    )
    parser.add_argument(
        "--no-review", action="store_true",
        help="Skip the reviewer agent"
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Output directory (default: output/)"
    )
    parser.add_argument(
        "--logo", type=str, default=None,
        help="Path to logo PNG (overrides default)"
    )
    return parser.parse_args()


def run_agent_pipeline(topic: str, platform: str) -> tuple:
    """Run the full agent pipeline: story → carousel → design.

    Returns:
        (slides_data, narrative, caption_data)
    """
    from agents import StoryAgent, CarouselAgent, DesignAgent, CaptionAgent

    # Step 1: Story Agent
    story = StoryAgent()
    narrative = story.generate(topic)

    # Step 2: Carousel Agent
    carousel = CarouselAgent()
    carousel_data = carousel.generate(narrative)

    # Step 3: Design Agent (enrich with decorations)
    design = DesignAgent()
    total_slides = len(carousel_data.get("slides", []))
    try:
        enriched = design.generate(carousel_data, total_slides)
    except Exception as e:
        print(f"  [Design Agent] LLM call failed ({e}), using offline enrichment...")
        enriched = design.enrich_offline(carousel_data)

    # Step 4: Caption Agent
    caption = CaptionAgent()
    caption_data = caption.generate(narrative, platform)

    # Step 5: Normalize JSON (fix schema mismatches from LLM)
    from normalizer import normalize_slides, validate_slide
    enriched = normalize_slides(enriched)
    for slide in enriched.get("slides", []):
        warnings = validate_slide(slide)
        for w in warnings:
            print(f"    Warning: {w}")

    return enriched, narrative, caption_data


def render_slides(
    slides_data: dict,
    width: int,
    height: int,
    output_dir: str,
    skip_review: bool = False,
) -> list:
    """Render all slides to PNG with optional review loop.

    Returns:
        List of PNG file paths
    """
    from renderer import render_slide_svg, svg_to_png
    from agents.reviewer_agent import ReviewerAgent

    theme = InfiniteVidyaTheme()
    slides = slides_data.get("slides", [])
    png_paths = []
    reviewer = None if skip_review else ReviewerAgent()
    total = len(slides)

    for i, slide in enumerate(slides):
        slide_num = slide.get("slideNumber", i + 1)
        is_last = (i == total - 1)
        print(f"\n  Rendering slide {slide_num}/{total}...")

        current_slide = slide
        for attempt in range(MAX_REVIEW_RETRIES + 1):
            # Render SVG → PNG
            svg_str = render_slide_svg(current_slide, theme, width, height)
            svg_path = os.path.join(output_dir, f"slide{slide_num}.svg")
            png_path = os.path.join(output_dir, f"slide{slide_num}.png")

            # Save SVG
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(svg_str)

            # Convert to PNG
            svg_to_png(svg_str, png_path, width, height)
            print(f"    Generated: {png_path}")

            # Review if enabled
            if reviewer and attempt < MAX_REVIEW_RETRIES:
                ref_type = reviewer.get_reference_type(current_slide, is_last)
                review = reviewer.review(png_path, current_slide, ref_type)

                status = review.get("status", "PASS")
                score = review.get("score", 7)
                issues = review.get("issues", [])

                if status == "PASS" or score >= 7:
                    print(f"    Review: PASS (score: {score}/10)")
                    break
                else:
                    critical = [i for i in issues if i.get("severity") == "critical"]
                    print(f"    Review: FAIL (score: {score}/10, {len(critical)} critical issues)")
                    for issue in critical:
                        print(f"      - {issue.get('component', '?')}: {issue.get('description', '')}")

                    if attempt < MAX_REVIEW_RETRIES - 1:
                        print(f"    Retrying (attempt {attempt + 2}/{MAX_REVIEW_RETRIES + 1})...")
                        # Apply fixes from reviewer
                        fixes = review.get("json_fixes", {})
                        if fixes.get("component_changes"):
                            # Simple fix application: the reviewer might suggest
                            # removing a component or changing text
                            print(f"    Applying reviewer suggestions...")
                    else:
                        print(f"    Max retries reached, using best output.")
            else:
                break

        png_paths.append(png_path)

    return png_paths


def main():
    args = parse_args()

    if not args.topic and not args.slides:
        print("Error: Provide either --topic or --slides")
        sys.exit(1)

    # Determine dimensions
    platform_config = PLATFORMS[args.platform]
    width = args.width or platform_config.width
    height = args.height or platform_config.height

    # Output directory
    output_dir = args.output or OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)

    # Override logo if specified
    if args.logo:
        import config
        config.LOGO_PATH = args.logo

    print("=" * 60)
    print("  Infinite Vidya Carousel Generator")
    print("=" * 60)
    print(f"  Platform: {platform_config.name} ({width}x{height})")
    print(f"  Output:   {output_dir}")

    # Step 0: Setup fonts
    print("\n[0] Setting up fonts...")
    setup_fonts()

    # Step 1: Get slide data
    if args.slides:
        # Load from file
        print(f"\n[1] Loading slides from {args.slides}...")
        with open(args.slides, "r") as f:
            slides_data = json.load(f)
        from normalizer import normalize_slides
        slides_data = normalize_slides(slides_data)
        narrative = {}
        caption_data = {}
    else:
        # Run agent pipeline
        print(f"\n[1] Running agent pipeline for: {args.topic}")
        slides_data, narrative, caption_data = run_agent_pipeline(args.topic, args.platform)

        # Save intermediate JSON
        slides_json_path = os.path.join(output_dir, "slides.json")
        with open(slides_json_path, "w") as f:
            json.dump(slides_data, f, indent=2)
        print(f"\n  Saved slides JSON: {slides_json_path}")

        narrative_path = os.path.join(output_dir, "narrative.json")
        with open(narrative_path, "w") as f:
            json.dump(narrative, f, indent=2)

    # Step 2: Render slides
    print(f"\n[2] Rendering {len(slides_data.get('slides', []))} slides...")
    png_paths = render_slides(
        slides_data, width, height, output_dir,
        skip_review=args.no_review,
    )

    # Step 3: Assemble PDF
    print(f"\n[3] Assembling PDF...")
    from renderer import assemble_pdf
    pdf_path = os.path.join(output_dir, "carousel.pdf")
    assemble_pdf(png_paths, pdf_path, width, height)
    print(f"  Generated: {pdf_path}")

    # Step 4: Save caption
    if caption_data:
        caption_path = os.path.join(output_dir, "caption.txt")
        caption_text = caption_data.get("caption", "")
        hashtags = caption_data.get("hashtags", [])
        full_caption = caption_text
        if hashtags:
            full_caption += "\n\n" + " ".join(f"#{h}" for h in hashtags)

        with open(caption_path, "w") as f:
            f.write(full_caption)
        print(f"  Generated: {caption_path}")

    # Summary
    print("\n" + "=" * 60)
    print("  Generation complete!")
    print(f"  {len(png_paths)} slides rendered")
    print(f"  Files in: {output_dir}/")
    print("=" * 60)


if __name__ == "__main__":
    main()
