"""Theme system for Infinite Vidya carousel slides.

The theme owns ALL visual decisions: colors, fonts, spacing, positions.
Agents never emit coordinates or visual properties.
"""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class ThemeVariant:
    """Color palette for a theme variant."""
    background: str
    text_primary: str
    text_secondary: str
    accent_gold: str
    accent_red: str
    accent_green: str
    card_bg: str
    card_border: str
    divider: str
    wave_colors: list = field(default_factory=list)


LIGHT_VARIANT = ThemeVariant(
    background="#F8F4EE",
    text_primary="#111111",
    text_secondary="#444444",
    accent_gold="#D89B00",
    accent_red="#C40000",
    accent_green="#25B33F",
    card_bg="#FFF8F0",
    card_border="#D89B00",
    divider="#D89B00",
    wave_colors=["#D89B00", "#E8C060", "#F0D890"],
)

DARK_VARIANT = ThemeVariant(
    background="#0A0A0A",
    text_primary="#FFFFFF",
    text_secondary="#CCCCCC",
    accent_gold="#D89B00",
    accent_red="#C40000",
    accent_green="#25B33F",
    card_bg="#1A1A1A",
    card_border="#D89B00",
    divider="#D89B00",
    wave_colors=["#D89B00", "#B8860B", "#8B6914"],
)


@dataclass
class InfiniteVidyaTheme:
    """Complete theme configuration.

    All layout constants are based on 1080x1350 (LinkedIn) and
    scaled proportionally for other platforms.
    """

    # --- Dimensions (base, scaled at render time) ---
    base_width: int = 1080
    base_height: int = 1350

    # --- Colors ---
    GOLD: str = "#D89B00"
    RED: str = "#C40000"
    GREEN: str = "#25B33F"
    BLACK: str = "#111111"
    WHITE: str = "#FFFFFF"
    CREAM: str = "#F8F4EE"
    LIGHT_GOLD_BG: str = "#FDF6E3"
    PINK_BG: str = "#FDE8E8"

    # --- Typography ---
    heading_font: str = "Montserrat"
    heading_weight: str = "800"  # ExtraBold
    body_font: str = "Montserrat"
    body_weight: str = "500"  # Medium
    body_bold_weight: str = "700"  # Bold
    logo_font: str = "Cinzel"
    logo_weight: str = "600"  # SemiBold

    # --- Font Sizes (px at 1080 base) ---
    title_size: int = 64
    subtitle_size: int = 44
    body_size: int = 36
    body_large_size: int = 40
    small_size: int = 24
    caption_size: int = 20
    stat_number_size: int = 240
    stat_label_size: int = 72
    slide_number_size: int = 42
    cta_headline_size: int = 56
    cta_subtext_size: int = 32
    numbered_item_title_size: int = 34
    numbered_item_desc_size: int = 28

    # --- Layout Positions (y-coordinates at 1080 base) ---
    # Logo
    logo_y: int = 20
    logo_height: int = 130
    logo_width: int = 520

    # Slide number tab
    slide_num_x: int = 0
    slide_num_y: int = 0
    slide_num_width: int = 85
    slide_num_height: int = 95
    slide_num_radius: int = 0

    # Dots decoration
    dots_x: int = 980
    dots_y: int = 30
    dots_cols: int = 3
    dots_rows: int = 3
    dots_spacing: int = 22
    dots_radius: int = 6

    # Content area
    content_x: int = 70
    content_y_start: int = 160
    content_width: int = 940
    content_max_y: int = 1200

    # Gold divider
    divider_height: int = 4
    divider_width: int = 250

    # Footer wave - starts high enough for dramatic streaks in bottom third
    wave_y: int = 1040
    wave_height: int = 310

    # Swipe arrow
    swipe_x: int = 880
    swipe_y: int = 1270
    swipe_size: int = 28

    # Component spacing
    component_gap: int = 45
    card_padding: int = 30
    card_radius: int = 16
    icon_size: int = 60
    checklist_icon_size: int = 40
    bullet_icon_size: int = 36

    # CTA specific
    cta_card_height: int = 300
    cta_bar_height: int = 140

    # Numbered list
    number_badge_size: int = 40

    # Icon grid
    icon_grid_icon_size: int = 70
    icon_grid_gap: int = 40

    def get_variant(self, variant: str = "light") -> ThemeVariant:
        """Get color variant."""
        if variant == "dark":
            return DARK_VARIANT
        return LIGHT_VARIANT

    def scale(self, value: int, target_width: int) -> int:
        """Scale a value proportionally to target dimensions."""
        return int(value * target_width / self.base_width)

    def scale_all(self, target_width: int, target_height: int) -> "InfiniteVidyaTheme":
        """Return a new theme scaled to target dimensions."""
        if target_width == self.base_width and target_height == self.base_height:
            return self

        import copy
        scaled = copy.deepcopy(self)
        ratio_w = target_width / self.base_width
        ratio_h = target_height / self.base_height

        # Scale all int fields that are pixel values
        pixel_fields = [
            'title_size', 'subtitle_size', 'body_size', 'body_large_size',
            'small_size', 'caption_size', 'stat_number_size', 'stat_label_size',
            'slide_number_size', 'cta_headline_size', 'cta_subtext_size',
            'numbered_item_title_size', 'numbered_item_desc_size',
            'logo_y', 'logo_height', 'logo_width',
            'slide_num_width', 'slide_num_height',
            'dots_x', 'dots_y', 'dots_spacing', 'dots_radius',
            'content_x', 'content_y_start', 'content_width', 'content_max_y',
            'divider_height', 'divider_width',
            'wave_y', 'wave_height',
            'swipe_x', 'swipe_y', 'swipe_size',
            'component_gap', 'card_padding', 'card_radius',
            'icon_size', 'checklist_icon_size', 'bullet_icon_size',
            'cta_card_height', 'cta_bar_height',
            'number_badge_size', 'icon_grid_icon_size', 'icon_grid_gap',
        ]

        for f in pixel_fields:
            val = getattr(self, f)
            # Use width ratio for x/width values, height ratio for y/height
            if 'y' in f or 'height' in f or f == 'wave_y':
                setattr(scaled, f, int(val * ratio_h))
            else:
                setattr(scaled, f, int(val * ratio_w))

        scaled.base_width = target_width
        scaled.base_height = target_height
        return scaled
