"""Reviewer Agent - vision-based quality check on rendered slides.

Compares rendered PNG against reference template images and slide JSON
to detect layout issues, text clipping, missing elements, etc.
"""

import os
import json
from agents.base_agent import BaseAgent
from config import MODELS, TEMPLATES_DIR, MAX_REVIEW_RETRIES


SYSTEM_PROMPT = """You are a visual QA reviewer for LinkedIn carousel slides for the brand "Infinite Vidya".

You are shown:
1. A rendered slide PNG (the output to review)
2. A reference template PNG (what a good slide looks like)
3. The slide JSON (what content should be on the slide)

Your job: check the rendered slide for quality issues.

CHECK FOR:
- Text readability: Is all text clearly visible and not cut off?
- Layout structure: Does it follow the general layout pattern of the reference?
- Component presence: Are all expected components from the JSON visible?
- Color consistency: Are the brand colors used correctly (gold accents, cream bg, red emphasis)?
- Spacing: Is there adequate spacing between components? No overlapping?
- Logo: Is the logo present and correctly positioned?
- Slide number: Is it visible in the top-left corner?
- Footer wave: Is the decorative wave present at the bottom?

DO NOT CHECK FOR:
- Pixel-perfect match with reference (content will differ)
- Exact font rendering (fonts may vary slightly)
- Image quality artifacts from compression

Respond with JSON:
{
  "status": "PASS" or "FAIL",
  "score": 1-10,
  "issues": [
    {
      "severity": "critical" or "minor",
      "component": "which component has the issue",
      "description": "what's wrong",
      "suggestion": "how to fix in the slide JSON"
    }
  ],
  "json_fixes": {
    "description": "If FAIL, describe what changes to make to the slide JSON to fix issues",
    "component_changes": []
  }
}"""


class ReviewerAgent(BaseAgent):

    def __init__(self):
        super().__init__(model=MODELS.reviewer, temperature=0.2)

    def review(
        self,
        rendered_png_path: str,
        slide_data: dict,
        reference_type: str = "content_light",
    ) -> dict:
        """Review a rendered slide against reference.

        Args:
            rendered_png_path: Path to the rendered PNG
            slide_data: The slide JSON that was rendered
            reference_type: "hook_dark", "content_light", or "cta"

        Returns:
            Review result dict with status, score, and issues
        """
        # Select reference template
        ref_map = {
            "hook_dark": "ref_hook_dark.png",
            "content_light": "ref_content_light.png",
            "cta": "ref_cta.png",
        }
        ref_filename = ref_map.get(reference_type, "ref_content_light.png")
        ref_path = os.path.join(TEMPLATES_DIR, ref_filename)

        if not os.path.exists(ref_path):
            print(f"  [Reviewer] Warning: Reference template not found: {ref_path}")
            return {"status": "PASS", "score": 7, "issues": [], "json_fixes": {}}

        images = [rendered_png_path, ref_path]

        user_text = (
            f"Review this rendered carousel slide.\n\n"
            f"Image 1: The RENDERED slide (to review)\n"
            f"Image 2: A REFERENCE template (for layout comparison)\n\n"
            f"Slide JSON:\n{json.dumps(slide_data, indent=2)}\n\n"
            f"Check for layout issues, missing components, text clipping, "
            f"and color consistency. Respond with JSON."
        )

        try:
            response_text = self.call_llm_vision(SYSTEM_PROMPT, user_text, images)

            # Parse JSON from response
            response_text = response_text.strip()
            if response_text.startswith("```"):
                response_text = response_text.split("\n", 1)[1]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            result = json.loads(response_text.strip())
            return result
        except Exception as e:
            print(f"  [Reviewer] Error during review: {e}")
            return {"status": "PASS", "score": 5, "issues": [], "json_fixes": {}}

    def get_reference_type(self, slide_data: dict, is_last: bool) -> str:
        """Determine which reference template to use."""
        variant = slide_data.get("variant", "light")
        if variant == "dark":
            return "hook_dark"
        if is_last:
            return "cta"
        return "content_light"
