# Infinite Vidya Carousel Generator

Automated LinkedIn/Instagram carousel generation system using OpenAI agents and deterministic SVG rendering.

## Architecture

```
Topic (input)
      │
      ▼
┌─────────────┐
│ Story Agent  │  GPT-4.1-mini  →  narrative arc (JSON)
└──────┬──────┘
       ▼
┌──────────────┐
│Carousel Agent│  GPT-4.1       →  per-slide content + component types
└──────┬───────┘
       ▼
┌──────────────┐
│ Design Agent │  GPT-4.1       →  enriched slide JSON (decorations added)
└──────┬───────┘
       ▼
┌──────────────┐
│  Renderer    │  Deterministic →  SVG → PNG (CairoSVG)
└──────┬───────┘
       ▼
┌──────────────┐
│Reviewer Agent│  GPT-4o vision →  QA check (PASS/FAIL, max 2 retries)
└──────┬───────┘
       ▼
┌──────────────┐
│PDF Assembler │  ReportLab     →  carousel.pdf
└──────┬───────┘
       ▼
┌──────────────┐
│Caption Agent │  GPT-4.1-mini  →  caption.txt
└──────────────┘
```

**Core principle:** LLM generates content only. The renderer owns all visual decisions (fonts, colors, positions, spacing).

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set OpenAI API key
export OPENAI_API_KEY="sk-..."

# 3. Setup fonts (auto-downloads Montserrat + Cinzel)
python font_setup.py
```

### Font Setup (first time)

The font setup requires `@fontsource` npm packages for woff2→ttf conversion:

```bash
npm install @fontsource/montserrat @fontsource/cinzel
pip install fonttools brotli

# Convert woff2 to ttf
python -c "
from fontTools.ttLib import TTFont
import os

base = 'node_modules/@fontsource'
mappings = {
    f'{base}/montserrat/files/montserrat-latin-800-normal.woff2': 'fonts/Montserrat-ExtraBold.ttf',
    f'{base}/montserrat/files/montserrat-latin-700-normal.woff2': 'fonts/Montserrat-Bold.ttf',
    f'{base}/montserrat/files/montserrat-latin-600-normal.woff2': 'fonts/Montserrat-SemiBold.ttf',
    f'{base}/montserrat/files/montserrat-latin-500-normal.woff2': 'fonts/Montserrat-Medium.ttf',
    f'{base}/montserrat/files/montserrat-latin-400-normal.woff2': 'fonts/Montserrat-Regular.ttf',
    f'{base}/cinzel/files/cinzel-latin-600-normal.woff2': 'fonts/Cinzel-SemiBold.ttf',
    f'{base}/cinzel/files/cinzel-latin-700-normal.woff2': 'fonts/Cinzel-Bold.ttf',
    f'{base}/cinzel/files/cinzel-latin-400-normal.woff2': 'fonts/Cinzel-Regular.ttf',
}
for src, dst in mappings.items():
    font = TTFont(src); font.flavor = None; font.save(dst)
    print(f'OK: {dst}')
"

# Install to system
python font_setup.py
```

## Usage

### Full pipeline (topic → slides)

```bash
python main.py --topic "Candidate applied 40 times, 0 callbacks" --platform linkedin
```

### Custom dimensions

```bash
python main.py --topic "Your topic" --platform instagram --width 1080 --height 1080
```

### Skip reviewer agent

```bash
python main.py --topic "Your topic" --no-review
```

### Render from existing slide JSON

```bash
python main.py --slides output/slides.json
```

### Test rendering (no OpenAI key needed)

```bash
python test_render.py
```

## Output

```
output/
  slide1.svg      # SVG source
  slide1.png      # Rendered PNG (1080x1350)
  ...
  slideN.png
  carousel.pdf    # All slides combined
  caption.txt     # Platform caption with hashtags
  slides.json     # Slide data (editable, re-renderable)
  narrative.json  # Story arc from Story Agent
```

## Supported Platforms

| Platform        | Dimensions  |
|-----------------|-------------|
| LinkedIn        | 1080 x 1350 |
| Instagram       | 1080 x 1080 |
| Instagram Story | 1080 x 1920 |

## Component Types

### Content Components

| Type            | Description                                           |
|-----------------|-------------------------------------------------------|
| `title`         | Large heading with multi-color parts                  |
| `body_text`     | Paragraph text with optional colored parts            |
| `stat_row`      | Large numbers with labels (hook slides)               |
| `bulletlist`    | Vertical bullet points                                |
| `checklist`     | Items with green check icons                          |
| `cross_bullet`  | Items with red X icons                                |
| `icon_info_card`| Icon + vertical bar + text                            |
| `numbered_list` | Numbered items with icons and descriptions            |
| `icon_grid`     | 3 icons in a row with labels                          |
| `callout_card`  | Gold-bordered emphasis box                            |
| `warning_card`  | Pink/red card with warning icon                       |
| `cta_card`      | Black card with gold text (lead magnet)               |
| `cta_bar`       | Black banner with action text                         |
| `footer_text`   | Small footer note                                     |

### Decoration Components (auto-added by Design Agent)

| Type            | Description                              |
|-----------------|------------------------------------------|
| `logo`          | Brand logo (centered top)                |
| `slide_number`  | Gold tab (top-left)                      |
| `dots`          | 3x3 dot grid (top-right)                |
| `gold_divider`  | Brush stroke separator                   |
| `footer_wave`   | Decorative gold wave (bottom)            |
| `swipe_arrow`   | "Swipe →" indicator (bottom-right)       |
| `growth_icon`   | Decorative growth trend arrow            |

### Slide Variants

- `dark` — Black background, gold accents (hook slides)
- `light` — Cream background, standard brand colors

## Slide JSON Schema

```json
{
  "slideNumber": 5,
  "variant": "light",
  "components": [
    {"type": "logo"},
    {"type": "slide_number"},
    {"type": "dots"},
    {"type": "title", "parts": [
      {"text": "It is called an ", "color": "black"},
      {"text": "Identity Headline.", "color": "red"}
    ]},
    {"type": "gold_divider"},
    {"type": "cross_bullet", "items": [
      "It is not your job title."
    ]},
    {"type": "footer_wave"},
    {"type": "swipe_arrow"}
  ]
}
```

### Text Part Properties

| Field           | Type    | Description                    |
|-----------------|---------|--------------------------------|
| `text`          | string  | The text content               |
| `color`         | string  | `black`, `red`, `gold`, `green`|
| `bold`          | bool    | Force bold weight              |
| `underline`     | bool    | Add underline decoration       |
| `underline_color`| string | Color of underline stroke      |

## Logo

Place your logo at `assets/logo.png`. For best results on light slides, use a transparent-background PNG.

## Cost Estimate

Per 10-slide carousel (with reviewer):
- Story Agent: ~$0.01
- Carousel Agent: ~$0.04
- Design Agent: ~$0.04
- Reviewer Agent: ~$0.10 (10 vision calls)
- Caption Agent: ~$0.01
- **Total: ~$0.20**

## Project Structure

```
infinite_vidya/
├── main.py                 # CLI orchestrator
├── config.py               # Platform + model config
├── theme.py                # Visual theme (colors, fonts, spacing)
├── font_setup.py           # Font download/install
├── test_render.py          # Test rendering (no API key needed)
├── requirements.txt
├── components/
│   ├── base.py             # Component base + SVG utilities
│   ├── logo.py
│   ├── slide_number.py
│   ├── title.py
│   ├── body_text.py
│   ├── stat_row.py
│   ├── checklist.py
│   ├── bulletlist.py
│   ├── cross_bullet.py
│   ├── icon_info_card.py
│   ├── numbered_list.py
│   ├── icon_grid.py
│   ├── callout_card.py
│   ├── warning_card.py
│   ├── cta_card.py
│   ├── cta_bar.py
│   ├── gold_divider.py
│   ├── footer_wave.py
│   ├── footer_text.py
│   ├── swipe_arrow.py
│   └── growth_icon.py
├── agents/
│   ├── base_agent.py       # OpenAI API wrapper
│   ├── story_agent.py
│   ├── carousel_agent.py
│   ├── design_agent.py
│   ├── reviewer_agent.py
│   └── caption_agent.py
├── renderer/
│   ├── svg_renderer.py     # SVG assembly
│   ├── png_exporter.py     # CairoSVG export
│   └── pdf_assembler.py    # ReportLab PDF
├── assets/
│   └── logo.png
├── fonts/                  # Auto-populated TTF files
├── templates/              # Reference PNGs for reviewer
└── output/                 # Generated files
```
