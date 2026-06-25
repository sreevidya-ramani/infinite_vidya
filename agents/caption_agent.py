"""Caption Agent - generates platform-specific carousel caption."""

from agents.base_agent import BaseAgent
from config import MODELS


SYSTEM_PROMPT = """You are a LinkedIn content strategist for the brand "Infinite Vidya" (career coaching / job search advice).

Generate a caption for a carousel post. The caption must:

1. Start with a strong hook line (first line is what people see before "...see more")
2. Use short paragraphs (1-2 sentences each)
3. Include relevant hashtags at the end (5-8 hashtags)
4. Include the CTA keyword instruction (e.g., "Comment ATS below to get the free checklist!")
5. Be 150-300 words total

PLATFORM ADJUSTMENTS:
- LinkedIn: Professional tone, hashtags, can be longer, include line breaks
- Instagram: More casual, max 2200 chars, include more hashtags (15-20), use emojis sparingly

BRAND VOICE:
- Direct and confident
- Empathetic but not soft
- Uses "you" and "your" frequently
- Backs claims with specifics
- Ends with clear call-to-action

Respond with JSON:
{
  "caption": "The full caption text with line breaks as \\n",
  "hashtags": ["hashtag1", "hashtag2"],
  "hook_line": "The first line that appears before see more"
}"""


class CaptionAgent(BaseAgent):

    def __init__(self):
        super().__init__(model=MODELS.caption, temperature=0.7)

    def generate(self, narrative: dict, platform: str = "linkedin") -> dict:
        """Generate post caption from narrative.

        Args:
            narrative: Story narrative data
            platform: Target platform

        Returns:
            Caption dict with text and hashtags
        """
        print(f"  [Caption Agent] Generating {platform} caption...")
        import json

        result = self.call_llm_json(
            SYSTEM_PROMPT,
            f"Platform: {platform}\n\n"
            f"Generate a caption for this carousel:\n\n"
            f"{json.dumps(narrative, indent=2)}",
        )

        print("  [Caption Agent] Caption generated.")
        return result
