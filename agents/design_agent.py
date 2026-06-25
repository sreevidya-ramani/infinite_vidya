"""Design Agent - enriches slides with decoration components and validates structure."""

from agents.base_agent import BaseAgent
from config import MODELS
from components import COMPONENTS


SYSTEM_PROMPT = """You are a slide layout specialist for the brand "Infinite Vidya".

You receive slide data and must:
1. Add appropriate decoration components (logo, slide_number, dots, footer_wave, swipe_arrow, gold_divider, growth_icon)
2. Validate that component types exist in the system
3. Ensure the slide won't be overcrowded (max 4 content components)
4. Add gold_divider after title components where it improves readability
5. Ensure proper icon choices for icon-based components

ICON NAMES AVAILABLE:
eye, person, target, warning, clock, search, lightbulb, briefcase, building, star, document

DECORATION RULES:
- "logo": Always add to every slide
- "slide_number": Add to light variant slides only
- "dots": Add to light variant slides only
- "footer_wave": Add to light variant slides (and optionally dark)
- "swipe_arrow": Add to all slides EXCEPT the last slide
- "gold_divider": Add after "title" components
- "growth_icon": Add to slides that have space (not CTA slides)

Respond with the enriched slides JSON:
{
  "slides": [...]
}"""


class DesignAgent(BaseAgent):

    def __init__(self):
        super().__init__(model=MODELS.design, temperature=0.3)

    def generate(self, carousel_data: dict, total_slides: int) -> dict:
        """Enrich slides with decoration components.

        Args:
            carousel_data: Output from CarouselAgent
            total_slides: Total number of slides for swipe_arrow logic

        Returns:
            Enriched slides structure
        """
        print("  [Design Agent] Adding decorations and validating layout...")

        import json

        # Add context about available components
        available = list(COMPONENTS.keys())

        result = self.call_llm_json(
            SYSTEM_PROMPT,
            f"Available component types: {available}\n"
            f"Total slides: {total_slides}\n\n"
            f"Enrich these slides with decoration components:\n\n"
            f"{json.dumps(carousel_data, indent=2)}",
            max_tokens=8192,
        )

        slides = result.get("slides", [])

        # Validate: ensure all component types exist
        for slide in slides:
            slide["components"] = [
                c for c in slide.get("components", [])
                if c.get("type") in COMPONENTS
            ]

        print(f"  [Design Agent] Finalized {len(slides)} slides.")
        return result

    def enrich_offline(self, carousel_data: dict) -> dict:
        """Fallback: add decorations without LLM call (deterministic)."""
        slides = carousel_data.get("slides", [])
        total = len(slides)

        for i, slide in enumerate(slides):
            variant = slide.get("variant", "light")
            components = slide.get("components", [])
            types_present = {c.get("type") for c in components}

            # Always add logo
            if "logo" not in types_present:
                components.insert(0, {"type": "logo"})

            # Light variant decorations
            if variant == "light":
                if "slide_number" not in types_present:
                    components.insert(0, {"type": "slide_number"})
                if "dots" not in types_present:
                    components.insert(0, {"type": "dots"})
                if "footer_wave" not in types_present:
                    components.append({"type": "footer_wave"})

            # Swipe arrow (not on last slide)
            if i < total - 1 and "swipe_arrow" not in types_present:
                components.append({"type": "swipe_arrow"})

            # Gold divider after title
            new_components = []
            for c in components:
                new_components.append(c)
                if c.get("type") == "title" and "gold_divider" not in types_present:
                    new_components.append({"type": "gold_divider"})
            components = new_components

            slide["components"] = components

        return {"slides": slides}
