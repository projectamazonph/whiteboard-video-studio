# Architecture

## System Overview

Whiteboard Video Studio is a 4-phase pipeline that transforms a topic description into a complete whiteboard-style animated training video. Each phase produces intermediate artifacts that feed into the next.

```
┌────────────────────────────────────────────────────────────┐
│                     INPUT: Topic / Script                    │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│ Phase 1: Script Generation  (generate-script.py)           │
│                                                            │
│  Hermes LLM or template engine generates:                  │
│  - Scene-by-scene script with narration text               │
│  - Visual element descriptions (headings, icons, lists)    │
│  - Per-scene timing and draw order                         │
│                                                            │
│  Output: scenes.json                                       │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│ Phase 2: Voiceover  (generate-voiceover.py)                │
│                                                            │
│  edge-tts: Microsoft Edge neural TTS (free, no API key)    │
│  - Per-scene WAV files aligned to narration text           │
│  - Combined full-narration.wav for complete audio track    │
│  - Optional: Coqui XTTS v2 voice cloning                   │
│                                                            │
│  Output: audio/*.wav                                       │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│ Phase 3: Whiteboard Rendering  (create-whiteboard-anim...) │
│                                                            │
│  Frame-by-frame rendering using MoviePy + Pillow + OpenCV  │
│  - Warm cream canvas with paper texture                    │
│  - Progressive stroke drawing animation                    │
│  - Animated hand cursor following draw path                │
│  - Text with character-by-character reveal                 │
│  - SVG icons rendered from geometric primitives            │
│                                                            │
│  Output: video/*.mp4 (one per scene)                       │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│ Phase 4: Assembly & Polish  (assemble-video.py)            │
│                                                            │
│  FFmpeg-based concatenation and encoding:                  │
│  - Concatenate all scene videos                            │
│  - Mux per-scene voiceover audio                           │
│  - Add intro/outro brand cards (FFmpeg drawtext)           │
│  - Optional background music (15-20% volume)               │
│  - Auto-generated SRT subtitles                            │
│  - Final H.264 encode (up to 1920×1080, 30fps)            │
│                                                            │
│  Output: final-video.mp4                                   │
└────────────────────────────────────────────────────────────┘
```

## Data Flow

```
Topic String
    │
    ▼
┌──────────────────────┐    ┌───────────────────┐
│ generate-script.py   │───→│ scenes.json        │
│ (LLM / templates)    │    │ - scenes[]         │
└──────────────────────┘    │   .id              │
                            │   .scene_type      │
┌──────────────────────┐    │   .narration       │
│ generate-voiceover.py│───→│   .duration_seconds│
│ (edge-tts)           │    │   .draw_order[]    │
└──────────────────────┘    └────────┬──────────┘
                                     │
                                     ▼
┌──────────────────────┐    ┌───────────────────┐
│ create-whiteboard-   │───→│ video/scene-N.mp4 │
│ animation.py         │    │ (one per scene)   │
│ (MoviePy+Pillow+CV)  │    └────────┬──────────┘
└──────────────────────┘              │
                                      ▼
┌──────────────────────┐    ┌───────────────────┐
│ assemble-video.py    │───→│ final-video.mp4    │
│ (FFmpeg)             │    │ + subtitles.srt    │
└──────────────────────┘    └───────────────────┘
```

## Tech Stack Details

### Animation Engine (MoviePy + Pillow + OpenCV)

Why not Manim CE? Manim CE cannot compile on ARM64 from source (missing precompiled wheels for pycairo/manimpango on aarch64). MoviePy + Pillow + OpenCV provides equivalent frame-by-frame rendering capabilities with:

- **Pros:** Works everywhere, no compilation needed, lightweight
- **Cons:** Slower than Manim for complex mathematical animations, but fine for whiteboard

The rendering engine:
1. Creates a white background canvas per frame
2. Renders SVG elements as PIL Images
3. Applies progressive stroke masking for draw effect
4. Overlays hand cursor at the draw point
5. Applies paper texture noise
6. Saves as PNG frames
7. Converts to MP4 via MoviePy or OpenCV

### Voiceover (edge-tts)

edge-tts is a Python wrapper around Microsoft Edge's free TTS API:
- No API key required
- Multiple voices and accents
- Natural neural TTS quality
- Supports SSML for fine control
- Fallback: gTTS if edge-tts unavailable

### Video Assembly (FFmpeg)

FFmpeg handles all video assembly:
- `concat` demuxer for joining scene videos (no re-encode)
- `amix` filter for combining narration + background music
- `drawtext` for intro/outro overlay text
- `subtitles` filter for burned-in captions
- `libx264` for final H.264 encoding

## Performance Characteristics

| Phase | Bottleneck | Limiting Factor | Optimization |
|-------|-----------|-----------------|--------------|
| Script gen | LLM latency | Model speed | Use templates for common topics |
| Voiceover | Network + TTS | edge-tts API rate | Combine clips at end |
| Rendering | CPU | Frame count | Use draft mode, parallel scenes |
| Assembly | Disk I/O | File sizes | Avoid re-encoding with concat |

## File Formats

| Artifact | Format | Codec | Notes |
|----------|--------|-------|-------|
| Script | JSON | — | Scene structure with narration |
| Voiceover | WAV | PCM 16-bit | Per-scene + combined |
| Scenes | MP4 | H.264 + AAC | One per scene |
| Subtitles | SRT | — | Timed text |
| Final | MP4 | H.264 + AAC | 1920×1080, 30fps, ~8Mbps |

## Dependencies Graph

```
ffmpeg (system)
  └── moviepy ──┐
  └── opencv    │
                ├── Pillow ← numpy
                │
edge-tts ───────┘
```

All free. All open-source. No paid APIs.
