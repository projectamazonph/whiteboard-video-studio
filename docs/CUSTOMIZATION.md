# Customization Guide

This guide covers how to customize every aspect of the Whiteboard Video Studio for your own brand, voice, and content.

## Brand Colors

Edit `brand/colors.json` to change the color palette:

### Structure

```json
{
  "canvas": "#FFFDF5",     // Whiteboard background
  "primary": "#1A1A2E",    // Main headings
  "accent": "#FF6B35",     // Highlights, CTAs
  "success": "#28A745",    // Positive indicators
  "error": "#DC3545",      // Warnings, mistakes
  "gold": "#FFD700",       // Achievements, premium
  "draw_ink": "#2C2C3E",   // Drawing stroke color
  "hand_fill": "#FFD5B8",  // Hand skin tone
  "shadow": "#C8C6BE",     // Shadows
  "text_body": "#3C3C48",  // Body text
  "subtitle": "#64646E"    // Secondary text
}
```

### Branding Scenarios

| Use Case | Primary | Accent | Canvas |
|----------|---------|--------|--------|
| Corporate | #1A365D (Navy) | #E53E3E (Red) | #FFFFFF (White) |
| Education | #2B6CB0 (Blue) | #DD6B20 (Orange) | #FFFFF0 (Ivory) |
| Health/Fitness | #276749 (Green) | #D69E2E (Gold) | #F0FFF4 (Mint) |
| Technology | #1A202C (Dark) | #3182CE (Blue) | #F7FAFC (Light) |
| Finance | #2C3E50 (Navy) | #27AE60 (Green) | #FEF9E7 (Warm) |
| Creative | #6B46C1 (Purple) | #F687B3 (Pink) | #FAF5FF (Lavender) |

## Hand Cursor

Replace `brand/hand-cursor.svg` with your own cursor design.

### Guidelines

- Keep the viewBox `0 0 60 80` for consistent positioning
- The pen tip should point to approximately `x=46, y=18` (where the drawing happens)
- Use transparent background (no filled rectangle)
- Maximum size: 60×80 pixels (scales proportionally)

## Intro/Outro Cards

The assembly script creates intro/outro cards using FFmpeg's `drawtext` filter.

### Customize Text

```bash
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --brand-title "Your Brand Name" \
  --output final-video.mp4
```

### Customize Duration

Edit the durations in `pipeline/assemble-video.py`:

```python
# Look for these constants (around line 150-170)
INTRO_DURATION = 4    # Change to your desired seconds
OUTRO_DURATION = 4    # Change to your desired seconds
```

### Customize Design

For more elaborate intro/outro, replace the `ffmpeg_create_intro()` and `ffmpeg_create_outro()` functions in `assemble-video.py` with your own FFmpeg drawtext commands or pre-rendered video clips.

## Script Templates

Built-in templates are in `pipeline/generate-script.py`. Add your own:

### Adding a New Template

```python
# Add to the TOPIC_TEMPLATES dictionary
MY_TEMPLATE = {
    "title": "Your Course Title",
    "topic": "Your course topic",
    "total_duration_seconds": 360,
    "scenes": [
        intro_scene("Your Title", "Your Subtitle", 25),
        concept_scene("scene-1", "Topic Heading",
            "Narration text here...",
            ["Bullet 1", "Bullet 2", "Bullet 3"],
            "lightbulb", 45),
        # ... more scenes
        outro_scene("Final message!", 15)
    ]
}

# Register the template
TOPIC_TEMPLATES["your keyword"] = MY_TEMPLATE
```

### Template Functions

| Function | Purpose |
|----------|---------|
| `intro_scene(title, subtitle, duration)` | Opening with brand |
| `concept_scene(id, heading, narration, bullets, icon, duration)` | Core teaching |
| `example_scene(id, heading, narration, example, icon, duration)` | Real-world example |
| `summary_scene(id, heading, points, duration)` | Key takeaways |
| `outro_scene(message, duration)` | CTA + closing |

## SVG Icons

The icon generator in `create-whiteboard-animation.py` creates SVG icons from keywords.

### Adding New Icons

```python
# In the _svg_* functions section, add your own:
def _svg_custom_icon(size, color):
    w, h = size
    r, g, b = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">
      <!-- Your SVG paths here -->
    </svg>'''

# Then register it in the icons dictionary:
icons = {
    # ... existing icons ...
    "your_keyword": _svg_custom_icon,
}
```

### Icon Design Tips

- Keep viewBox the same as the size parameter
- Use `fill="none"` with `stroke="rgb(r,g,b)"` for drawing effect
- Keep stroke width proportional (use `max(2, w//35)` formulas)
- Simple geometric shapes work best (circles, lines, rectangles)
- 3-5 shapes per icon maximum

## Scene Positions

Positions are defined in `create-whiteboard-animation.py`:

```python
positions = {
    "center": (w//2 - 200, h//2 - 20),
    "top": (w//2 - 200, margins["t"]),
    "top_left": (margins["l"], margins["t"]),
    # ... add your own:
    "bottom_center": (w//2 - 200, h - 150),
    "middle": (w//2 - 200, h//2),
    "custom_spot": (300, 400),
}
```

## Background Music

Free royalty-free music sources:

| Source | License | Attribution |
|--------|---------|-------------|
| [Pixabay Music](https://pixabay.com/music/) | CC0 | Not required |
| [Freesound](https://freesound.org/) | CC0/CC-BY | Varies |
| [YouTube Audio Library](https://studio.youtube.com/) | Free | Not required |
| [Uppbeat](https://uppbeat.io/) | Free tier | Attribution required |

Usage:
```bash
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --music /path/to/music.mp3 \
  --music-volume 0.15 \
  --output final-video.mp4
```

The `--music-volume` flag controls the background music level (0.0 to 1.0). Recommended: 0.10-0.20.

## Output Resolution

| Flag | Resolution | Use Case |
|------|-----------|----------|
| *(default)* | 1920×1080 | Production videos |
| `--draft` | 854×480 | Preview/testing |

For custom resolution, edit `create-whiteboard-animation.py`:
```python
RESOLUTIONS = {
    "1080p": (1920, 1080),
    "720p":  (1280, 720),
    "draft": (854, 480),
    "custom": (1440, 1080),  # Add your own
}
```

## Video Bitrate

```bash
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --bitrate "12M" \
  --output final-video.mp4
```

| Quality | Bitrate | File Size (10 min) |
|---------|---------|-------------------|
| Low | 3M | ~225 MB |
| Medium | 6M | ~450 MB |
| High | 8M | ~600 MB |
| Premium | 12M | ~900 MB |

## Adding More Scene Types

To add a new scene type (e.g., `comparison`):

### 1. Create the scene template in `generate-script.py`:

```python
def comparison_scene(scene_id, heading, left_col, right_col, duration=40):
    return {
        "id": scene_id,
        "scene_type": "comparison",
        "narration": f"Let's compare {left_col['title']} and {right_col['title']}...",
        "duration_seconds": duration,
        "draw_order": [
            create_heading_element(heading, "top", 44),
            create_list_element(left_col['items'], "left", 24, "accent"),
            create_list_element(right_col['items'], "right", 24, "success"),
        ]
    }
```

### 2. Handle the new type in the renderer:

The renderer handles elements by their `type` field (`text`, `heading`, `icon`, `list`), not by `scene_type`. So any new scene type just needs proper `draw_order` elements and it renders automatically.

## Full Pipeline Customization

For deep customization, modify these files:

| File | What to Change |
|------|---------------|
| `pipeline/generate-script.py` | Templates, scene types, content structure |
| `pipeline/generate-voiceover.py` | Voice selection, SSML, post-processing |
| `pipeline/create-whiteboard-animation.py` | Drawing speed, hand movement, colors, layout |
| `pipeline/assemble-video.py` | Intro/outro design, transitions, encoding settings |
| `brand/colors.json` | Brand color palette |
| `brand/hand-cursor.svg` | Drawing hand appearance |
