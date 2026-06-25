"""Base agent class with OpenAI API integration."""

import json
import os
from typing import Optional
from openai import OpenAI


class BaseAgent:
    """Base class for all agents."""

    def __init__(self, model: str, temperature: float = 0.7):
        self.model = model
        self.temperature = temperature
        self.client = OpenAI()  # Uses OPENAI_API_KEY env var

    def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[dict] = None,
        max_tokens: int = 4096,
    ) -> str:
        """Call OpenAI API and return response text."""
        kwargs = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        if response_format:
            kwargs["response_format"] = response_format

        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content

    def call_llm_json(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 4096,
    ) -> dict:
        """Call OpenAI API and parse JSON response."""
        text = self.call_llm(
            system_prompt,
            user_prompt,
            response_format={"type": "json_object"},
            max_tokens=max_tokens,
        )

        # Clean up potential markdown fencing
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        return json.loads(text)

    def call_llm_vision(
        self,
        system_prompt: str,
        user_text: str,
        images: list,
        max_tokens: int = 2048,
    ) -> str:
        """Call OpenAI API with image inputs (vision)."""
        import base64

        content = [{"type": "text", "text": user_text}]
        for img_path in images:
            with open(img_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode()
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{img_b64}",
                    "detail": "high",
                },
            })

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.3,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content},
            ],
        )
        return response.choices[0].message.content
