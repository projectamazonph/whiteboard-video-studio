# Voice Cloning Guide

Clone your own voice for personalized training video narration — using free, open-source tools.

## Overview

| Tool | Quality | Speed | License | Cost |
|------|---------|-------|---------|------|
| **Coqui XTTS v2** | ⭐⭐⭐⭐⭐ | Moderate | CC BY-NC 4.0 | Free |
| **OpenVoice v2** | ⭐⭐⭐⭐ | Fast | MIT | Free |
| **edge-tts** (no clone) | ⭐⭐⭐⭐ | Instant | Free | Free |

## Option 1: Coqui XTTS v2 (Recommended)

Best quality, supports voice cloning from 30-60 seconds of audio.

### Step 1: Install

```bash
source .venv-whiteboard/bin/activate
pip install TTS
```

This downloads the XTTS v2 model (~2GB) on first use.

### Step 2: Record Your Voice Sample

Record 30-60 seconds of clear speech:

```
🎯 DO:
  - Read naturally, as if teaching
  - Quiet room, no echo/reverb
  - Normal speaking volume and pace
  - WAV format, 16-bit, 22.05kHz mono
  - Sample: "Hi, I'm [name] and welcome to this training..."

❌ DON'T:
  - Don't use background music
  - Don't whisper or shout
  - Don't record in noisy environments
  - Don't use phone speakerphone
```

### Step 3: Clean the Audio (Optional but Recommended)

```bash
# Remove silence at start/end
ffmpeg -i my-voice.wav -af silenceremove=start_periods=1:start_silence=0.5:start_threshold=-30dB:detection=peak,areverse,silenceremove=start_periods=1:start_silence=0.5:start_threshold=-30dB:detection=peak,areverse cleaned.wav

# Normalize volume
ffmpeg -i cleaned.wav -af loudnorm=I=-16:LRA=11:TP=-1.5 normalized.wav
```

### Step 4: Test the Clone

```bash
python3 -c "
from TTS.api import TTS
tts = TTS('tts_models/multilingual/multi-dataset/xtts_v2')
tts.tts_to_file(
    text='Hello, this is my cloned voice speaking.',
    file_path='test-output.wav',
    speaker_wav='normalized.wav',
    language='en'
)
print('✅ Voice clone test complete: test-output.wav')
"
```

### Step 5: Use in Pipeline

```bash
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --clone-model tts_models/multilingual/multi-dataset/xtts_v2 \
  --clone-ref /path/to/normalized.wav \
  --output audio/
```

## Option 2: OpenVoice v2 (Lighter Alternative)

```bash
pip install openvoice
```

Then follow the [OpenVoice GitHub](https://github.com/myshell-ai/OpenVoice) instructions.

## Option 3: edge-tts (No Clone, Still Great)

If you don't need voice cloning, edge-tts provides excellent neural voices for free:

```bash
python3 pipeline/generate-voiceover.py \
  --script scenes.json \
  --voice en-PH-AngeloNeural \
  --output audio/
```

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| Model download fails | Network issue | Use VPN or download model manually from HuggingFace |
| Out of memory | GPU VRAM insufficient | Add `--use-cpu` flag |
| Robotic output | Poor quality reference | Re-record with better audio equipment |
| Wrong pronunciation | TTS misinterpretation | Add phonetic spelling or SSML |
| "Module 'TTS' not found" | Not installed | `pip install TTS` |
| Slow on ARM64 | No GPU acceleration | Render overnight; use draft for development |

## Model Files

Coqui XTTS v2 model location (after first run):
```
~/.local/share/tts/tts_models/multilingual/multi-dataset/xtts_v2/
```

To reuse across sessions, keep this directory.

## License Notice

- **Coqui XTTS v2:** CC BY-NC 4.0 — not for commercial use
- **OpenVoice:** MIT — permissive
- **edge-tts:** Free for any use (Microsoft service)

For commercial training videos, prefer edge-tts or purchase a commercial Coqui license.
