<div align="center">
  <img src="brand/hand-cursor.svg" alt="Whiteboard Video Studio" width="100" />
  <h1>🎬 Whiteboard Video Studio</h1>
  <p><strong>Generate professional whiteboard-style animated training videos — 100% free, no paid APIs</strong></p>

  <p>
    <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License" />
    <img src="https://img.shields.io/badge/python-3.10%2B-brightgreen" alt="Python" />
    <img src="https://img.shields.io/badge/status-stable-success" alt="Status" />
    <img src="https://img.shields.io/badge/cost-%E2%82%B10.00-orange" alt="Cost: Free" />
  </p>
</div>


## 📊 Codegraph

See [codegraphs/whiteboard-video-studio.md](./codegraphs/whiteboard-video-studio.md) for the full dependency graph.

---

**Whiteboard Video Studio** is a complete open-source pipeline for generating whiteboard-style animated training videos with voiceover, animated hand-drawing effects, and professional branding. Built for educators, coaches, and content creators who want high-quality video content without paying for expensive video production tools or APIs.

<p align="center">
  <b>Script → Voiceover → Whiteboard Animation → Final Video</b>
  <br />
  <i>All in one command. All free.</i>
</p>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎨 **Whiteboard Animation** | Hand-drawn effect with progressive stroke drawing, tremor, and animated hand cursor |
| 🗣️ **Neural Voiceover** | Natural-sounding TTS via edge-tts (Microsoft Edge) — multiple voices, accents, languages |
| 🎯 **Voice Cloning** | Clone your own voice using Coqui XTTS v2 (free, open-source) |
| 🏷️ **Branded Output** | Custom colors, intro/outro cards, consistent visual identity |
| 📝 **Auto Script Generation** | Generate complete video scripts from a topic or outline |
| 💬 **Auto Subtitles** | SRT subtitle generation with scene-accurate timing |
| 🎶 **Background Music** | Optional royalty-free background music support |
| 🚀 **One-Command Pipeline** | `run-pipeline.sh --topic "Your Topic" --output video.mp4` |
| 💰 **100% Free** | Zero paid APIs, zero subscriptions, zero watermarks |

## 📋 Pipeline Overview

```
INPUT: Topic or Script Text
       │
       ▼
┌─────────────────────────────────────────┐
│ Phase 1: Script Generation              │
│ Generate structured JSON with scenes     │
│ Each scene = narration + visual elements │
└─────────────────────┬───────────────────┘
                      │ scenes.json
                      ▼
┌─────────────────────────────────────────┐
│ Phase 2: Voiceover                      │
│ edge-tts neural TTS per scene           │
│ Per-scene WAV + combined track          │
└─────────────────────┬───────────────────┘
                      │ audio/*.wav
                      ▼
┌─────────────────────────────────────────┐
│ Phase 3: Whiteboard Rendering           │
│ Frame-by-frame progressive drawing      │
│ Animated hand cursor + text reveal      │
└─────────────────────┬───────────────────┘
                      │ video/*.mp4
                      ▼
┌─────────────────────────────────────────┐
│ Phase 4: Assembly & Polish              │
│ Concatenate + sync audio + brand cards  │
│ Subtitles + BGM + final H.264 encode    │
└─────────────────────┬───────────────────┘
                      │
                      ▼
              🎬 final-video.mp4
```

## 🚀 Quick Start

### Prerequisites

```bash
# System dependencies
sudo apt-get install -y ffmpeg python3 python3-pip python3-venv
```

### Setup

```bash
# Clone the repo
git clone https://github.com/your-username/whiteboard-video-studio.git
cd whiteboard-video-studio

# Create virtual environment and install dependencies
python3 -m venv .venv-whiteboard
source .venv-whiteboard/bin/activate
pip install -r requirements.txt

# Or use the automated setup
bash setup.sh
```

### Generate Your First Video

**One command — from topic to final video:**
```bash
source .venv-whiteboard/bin/activate

bash run-pipeline.sh \
  --topic "Amazon PPC Keyword Research" \
  --voice en-PH-AngeloNeural \
  --output my-first-video.mp4
```

**Or step-by-step for more control:**
```bash
source .venv-whiteboard/bin/activate

# Step 1: Generate script
python3 pipeline/generate-script.py \
  --topic "Amazon PPC Bid Optimization" \
  --output scenes.json

# Step 2: Generate voiceover
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --voice en-PH-AngeloNeural \
  --output audio/ --combine

# Step 3: Render whiteboard scenes
python3 pipeline/create-whiteboard-animation.py \
  --script scenes.json \
  --output video/

# Step 4: Assemble final video
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --output final-video.mp4
```

## 📖 Usage Guide

### Script Generation

The script generator creates a structured JSON file with scenes, narration text, and visual element descriptions.

```bash
python3 pipeline/generate-script.py \
  --topic "Your Training Topic" \
  --title "Optional Custom Title" \
  --output scenes.json
```

**Built-in templates** are available for common Amazon PPC topics:
- `keyword research` / `ppc keywords` — Amazon PPC Keyword Research
- `bid optimization` / `ppc bids` — Amazon PPC Bid Optimization
- `listing optimization` / `amazon listing` — Amazon Product Listing Optimization

For custom topics, a generic 5-scene template is generated automatically.

### Voiceover

**Available voices** (list with `--list-voices`):

| Voice ID | Style | Best For |
|----------|-------|----------|
| `en-PH-AngeloNeural` | Male, Filipino | 🇵🇭 Filipino audience |
| `en-PH-RosaNeural` | Female, Filipino | 🇵🇭 Filipino audience |
| `en-US-JennyNeural` | Female, warm US | General training |
| `en-US-GuyNeural` | Male, professional US | Tech/business |
| `en-GB-SoniaNeural` | Female, British UK | Formal content |
| `en-AU-NatashaNeural` | Female, Australian AU | Casual/friendly |

```bash
# Standard voiceover
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --voice en-PH-AngeloNeural \
  --output audio/ --combine

# With pitch/rate adjustment
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --voice en-US-JennyNeural \
  --pitch "+10Hz" --rate "-10%" \
  --output audio/ --combine
```

### Scene Rendering

```bash
# Render all scenes (production quality)
python3 pipeline/create-whiteboard-animation.py \
  --script scenes.json \
  --output video/

# Draft mode for quick preview (854×480, 15fps)
python3 pipeline/create-whiteboard-animation.py \
  --script scenes.json \
  --draft --output video/

# Render a single scene
python3 pipeline/create-whiteboard-animation.py \
  --script scenes.json \
  --scene scene-1 \
  --output video/
```

### Assembly & Final Video

```bash
# Standard assembly
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --output final-video.mp4

# With background music
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --music /path/to/royalty-free-music.mp3 \
  --music-volume 0.15 \
  --output final-video.mp4

# Without intro/outro branding
python3 pipeline/assemble-video.py \
  --scenes scenes.json \
  --video-dir video/ \
  --audio-dir audio/ \
  --no-intro --no-outro \
  --output final-video.mp4
```

## 🎨 Whiteboard Animation

The rendering engine creates the hand-drawn whiteboard effect through:

### Drawing Technique

1. **Stroke Progression** — Each SVG element draws incrementally frame by frame (0% → 100%), simulating a hand drawing the stroke
2. **Hand Cursor** — A hand-holding-marker graphic animates along the stroke path, slightly ahead of the drawn line
3. **Tremor Effect** — Small random offsets (±1-2px) create human-like imperfection
4. **Sequential Drawing** — Elements draw one at a time, never multiple simultaneously
5. **Text Reveal** — Characters appear one by one with slight rotation jitter

### Timing

| Element | Draw Time | Hand Speed |
|---------|-----------|------------|
| Text heading | 0.8-1.2s | ~300 px/s |
| Icon | 1.0-1.5s | ~200 px/s |
| Bullet point | 0.6-1.0s | ~250 px/s |
| Full list (5 items) | 3-5s | — |

### Canvas Style

- **Background:** Warm cream (#FFFDF5), not pure white
- **Texture:** Subtle noise overlay (3-8px variance) for paper feel
- **Ink Color:** Deep charcoal (#2C2C3E) for drawn elements
- **Accent Color:** Orange (#FF6B35) for highlights and emphasis

## 🎯 Script Structure

The `scenes.json` file follows this structure:

```json
{
  "title": "Video Title",
  "topic": "Topic description",
  "total_duration_seconds": 360,
  "scenes": [
    {
      "id": "scene-1",
      "scene_type": "intro | concept | example | summary | outro",
      "narration": "Voiceover text for this scene...",
      "duration_seconds": 30,
      "draw_order": [
        { "type": "text",    "content": "Hello",  "position": "center", "size": 48, "color": "primary" },
        { "type": "heading", "content": "Title",  "position": "top",    "size": 56, "color": "primary" },
        { "type": "icon",    "description": "target", "position": "right", "size": 120, "color": "accent" },
        { "type": "list",    "items": ["Point 1", "Point 2"], "position": "center", "size": 28, "color": "draw_ink" }
      ]
    }
  ]
}
```

### Scene Types

| Type | Purpose | Typical Duration |
|------|---------|-----------------|
| `intro` | Opening title + hook | 15-25s |
| `concept` | Explain a core idea | 35-55s |
| `example` | Show a real example | 40-55s |
| `summary` | Recap key points | 25-35s |
| `outro` | CTA + closing | 10-15s |

### Positions

`center`, `top`, `top_left`, `top_right`, `middle_left`, `middle_right`, `below_title`, `right`, `left`, `title`, `subtitle`, `bottom_left`, `bottom_right`

### Icon Keywords

The SVG icon generator recognizes these description keywords:
`magnifying_glass`, `target`, `lightbulb`, `chart_up`, `star`, `check`, `cross`, `arrow_right`, `arrow_up`, `dollar`, `people`, `computer`, `book`, `gear`, `trophy`, `shield`

### Colors

`primary` (#1A1A2E), `accent` (#FF6B35), `draw_ink` (#2C2C3E), `success` (#28A745), `gold` (#FFD700), `error` (#DC3545)

## 🔧 Customization

### Brand Colors

Edit `brand/colors.json` to customize the color palette for your own brand:

```json
{
  "canvas": "#FFFDF5",
  "primary": "#1A1A2E",
  "accent": "#FF6B35",
  "success": "#28A745",
  "gold": "#FFD700"
}
```

### Hand Cursor

The hand cursor SVG is at `brand/hand-cursor.svg`. Replace or modify it to change the drawing hand appearance.

### Intro/Outro Cards

Assembly uses FFmpeg `drawtext` filters for intro/outro cards. Customize the text, colors, and duration in `pipeline/assemble-video.py` or via command-line flags.

### Script Templates

Built-in script templates are in `pipeline/generate-script.py`. Add your own by extending the `TOPIC_TEMPLATES` dictionary with keyword → script mappings.

## 🎙️ Voice Cloning

Clone your own voice for a truly personalized narration — zero cost, using Coqui XTTS v2.

### Quick Steps

```bash
# 1. Install TTS
pip install TTS

# 2. Record a 30-60 second voice sample (clean, no background noise)
#    Save as my-voice.wav

# 3. Generate voiceover with cloned voice
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --clone-model tts_models/multilingual/multi-dataset/xtts_v2 \
  --clone-ref /path/to/my-voice.wav \
  --output audio/
```

**Full guide in [docs/VOICE_CLONING.md](docs/VOICE_CLONING.md)**

### Voice Quality Tips

| Factor | Recommendation |
|--------|---------------|
| Recording length | 30-60 seconds minimum |
| Background noise | None — use quiet room |
| Speaking pace | Natural, conversational |
| Audio format | WAV, 16-bit, 22.05kHz mono |
| Loudness | Normalized to -16 LUFS |

## 📁 Directory Structure

```
whiteboard-video-studio/
├── README.md                       ← You are here
├── LICENSE                         ← MIT License
├── .gitignore
├── requirements.txt                ← Python dependencies
├── setup.sh                        ← Automated setup
├── run-pipeline.sh                 ← One-command pipeline
├── pipeline/
│   ├── generate-script.py          ← Phase 1: Script generation
│   ├── generate-voiceover.py       ← Phase 2: TTS voiceover
│   ├── create-whiteboard-animation.py  ← Phase 3: Rendering engine
│   └── assemble-video.py           ← Phase 4: Assembly & encoding
├── brand/
│   ├── colors.json                 ← Brand color palette
│   └── hand-cursor.svg             ← Drawing hand SVG
├── docs/
│   ├── ARCHITECTURE.md             ← System architecture
│   ├── VOICE_CLONING.md            ← Voice cloning guide
│   └── CUSTOMIZATION.md            ← Customization guide
└── examples/
    └── sample-script.json          ← Example generated script
```

## ⚡ Performance

| Mode | Resolution | FPS | Approx. Render Time* |
|------|-----------|-----|---------------------|
| Draft | 854×480 | 15 | 2-5 min |
| Standard | 1280×720 | 24 | 10-20 min |
| Production | 1920×1080 | 30 | 20-45 min |

*Per 3-5 minutes of video on a modern CPU

### Tips for Faster Rendering

- Use `--draft` mode during development
- Render scenes independently in parallel
- Keep icons simple (3-5 shapes per icon)
- Close memory-intensive applications during assembly

## ⚠️ Known Issues & Pitfalls

| Issue | Solution |
|-------|----------|
| `edge-tts` needs internet first-run | Run a test voiceover before batch processing |
| ARM64: Manim CE won't compile | MoviePy+OpenCV is used instead — works fine |
| Voice cloning: ~2GB model download | Schedule overnight on fast connection |
| 10-min video: 30-60 min render | Use `--draft` for preview, production overnight |
| High RAM usage during assembly | Close other apps, ~4GB recommended |
| SVG too complex slows rendering | Keep icons to 3-5 geometric shapes |
| System Python externally managed | Always use the virtual environment |

## 🧪 Tech Stack

| Layer | Tool | License | Cost |
|-------|------|---------|------|
| Animation Engine | [MoviePy](https://zulko.github.io/moviepy/) + [Pillow](https://python-pillow.org/) + [OpenCV](https://opencv.org/) | MIT | Free |
| SVG Icons | Custom Python SVG generator | MIT | Free |
| Voiceover | [edge-tts](https://github.com/rany2/edge-tts) | GPLv3 | Free |
| Voice Cloning | [Coqui TTS](https://github.com/coqui-ai/TTS) (XTTS v2) | CC BY-NC 4.0 | Free |
| Video Processing | [FFmpeg](https://ffmpeg.org/) | LGPL | Free |

## 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Ways to contribute:
- 🎨 Add more SVG icon templates
- 🗣️ Improve the voiceover pipeline
- 🌍 Add script templates for new topics
- 🐛 Report bugs and suggest features
- 📝 Improve documentation

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

**Note:** The Coqui TTS XTTS v2 voice cloning model is licensed under CC BY-NC 4.0. For commercial use, use edge-tts voices instead.

## 🙏 Acknowledgments

- Built for the [Project Amazon PH](https://www.facebook.com/projectamazonph) community
- Inspired by RSA Animate and Videoscribe whiteboard animation style
- Powered by open-source tools — no paid APIs involved

---

<div align="center">
  <p>
    <strong>Built with ❤️ for Filipino VAs and online educators</strong>
  </p>
  <p>
    <a href="https://www.facebook.com/projectamazonph">Project Amazon PH</a> ·
    <a href="https://ph.linkedin.com/in/ryandabao">Ryan Roland Dabao</a>
  </p>
</div>
