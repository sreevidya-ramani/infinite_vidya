"""Story Agent - converts raw topic/idea into a narrative arc."""

from agents.base_agent import BaseAgent
from config import MODELS


SYSTEM_PROMPT = """You are a LinkedIn carousel storytelling expert for the brand "Infinite Vidya" (career coaching / job search advice).

Your job: take a raw topic idea and produce a compelling narrative arc for a 8-10 slide LinkedIn carousel.

The narrative must follow this structure:
1. HOOK - Dramatic opening that stops the scroll (numbers, bold claim, pain point)
2. CONTEXT - Set the scene, introduce the character/situation (1-2 slides)
3. PROBLEM - What went wrong, the core issue (1-2 slides)
4. DISCOVERY - The insight or turning point (1-2 slides)
5. SOLUTION/FIX - What was changed (1-2 slides)
6. RESULT - The outcome, transformation (1 slide)
7. CTA - Call to action with lead magnet (1 slide)

Guidelines:
- Write in second person or third person storytelling style
- Use concrete numbers and specifics (not vague claims)
- Each slide beat should have a clear single message
- The hook must be dramatic enough to stop scrolling
- The CTA should offer a free resource related to the topic
- Keep language simple, punchy, direct

Respond with a JSON object with this structure:
{
  "title": "Carousel title for internal reference",
  "total_slides": 8-10,
  "narrative": [
    {
      "slide_number": 1,
      "beat": "hook|context|problem|discovery|solution|result|cta",
      "message": "The single key message for this slide",
      "details": "Additional context or supporting points",
      "tone": "dramatic|empathetic|educational|urgent|celebratory"
    }
  ],
  "lead_magnet": {
    "name": "Name of the free resource",
    "keyword": "Comment keyword to get it",
    "benefits": ["benefit 1", "benefit 2", "benefit 3"]
  }
}"""


class StoryAgent(BaseAgent):

    def __init__(self):
        super().__init__(model=MODELS.story, temperature=0.8)

    def generate(self, topic: str) -> dict:
        """Generate narrative arc from topic.

        Args:
            topic: Raw topic or story idea

        Returns:
            Narrative structure dict
        """
        print("  [Story Agent] Generating narrative arc...")
        result = self.call_llm_json(
            SYSTEM_PROMPT,
            f"Create a LinkedIn carousel narrative for this topic:\n\n{topic}",
        )
        print(f"  [Story Agent] Generated {len(result.get('narrative', []))} slide beats.")
        return result
