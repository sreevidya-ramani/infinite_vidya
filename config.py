"""Platform dimensions and model configuration."""

from dataclasses import dataclass
from typing import Optional
import os


@dataclass
class PlatformConfig:
    name: str
    width: int
    height: int


PLATFORMS = {
    "linkedin": PlatformConfig("LinkedIn", 1080, 1350),
    "instagram": PlatformConfig("Instagram", 1080, 1080),
    "instagram_story": PlatformConfig("Instagram Story", 1080, 1920),
}


@dataclass
class ModelConfig:
    story: str = "gpt-4.1-mini"
    carousel: str = "gpt-4.1"
    design: str = "gpt-4.1"
    reviewer: str = "gpt-4o"
    caption: str = "gpt-4.1-mini"


MODELS = ModelConfig()

# Paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
FONTS_DIR = os.path.join(PROJECT_ROOT, "fonts")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")
TEMPLATES_DIR = os.path.join(PROJECT_ROOT, "templates")

LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")

# Reviewer
MAX_REVIEW_RETRIES = 2
