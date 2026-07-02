#!/usr/bin/env python3
"""
Voiceover Generator for Whiteboard Training Videos.
Uses edge-tts (free Microsoft Edge TTS) for natural-sounding narration.
Supports voice cloning reference for Coqui TTS (see voice-cloning-guide.md).
"""

import argparse, json, os, asyncio, sys, shutil
from pathlib import Path

try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False


# ── AVAILABLE VOICES ─────────────────────────────────────────────────────────

AVAILABLE_VOICES = [
    # English (various accents)
    ("en-US-JennyNeural", "Female", "US", "Professional, clear, warm"),
    ("en-US-GuyNeural", "Male", "US", "Professional, authoritative"),
    ("en-US-AriaNeural", "Female", "US", "Expressive, versatile"),
    ("en-US-DavisNeural", "Male", "US", "Casual, friendly"),
    ("en-GB-SoniaNeural", "Female", "UK", "Refined, formal"),
    ("en-GB-RyanNeural", "Male", "UK", "Warm, engaging"),
    ("en-AU-NatashaNeural", "Female", "AU", "Friendly, casual"),
    ("en-AU-WilliamNeural", "Male", "AU", "Professional, relaxed"),
    ("en-IN-NeerjaNeural", "Female", "IN", "Clear, neutral English"),
    ("en-IN-PrabhatNeural", "Male", "IN", "Professional, clear"),
    # Filipino / Philippine English
    ("en-PH-AngeloNeural", "Male", "PH", "Natural Filipino English, best for PH audience"),
    ("en-PH-RosaNeural", "Female", "PH", "Natural Filipino English, best for PH audience"),
    # Other languages mixed with English
    ("fil-PH-AngeloNeural", "Male", "PH", "Filipino language voice"),
    ("fil-PH-BlessicaNeural", "Female", "PH", "Filipino language voice"),
]

VOICE_MAP = {v[0]: v for v in AVAILABLE_VOICES}


def list_voices():
    """Display available voices."""
    print("Available edge-tts voices:")
    print(f"{'Voice ID':<30} {'Lang':<8} {'Style':<50}")
    print("-" * 90)
    for vid, gender, lang, desc in AVAILABLE_VOICES:
        print(f"{vid:<30} {lang:<8} {gender}, {desc:<40}")


async def generate_voiceover_async(text, output_path, voice="en-US-JennyNeural", pitch="+0Hz", rate="+0%"):
    """Generate voiceover audio file using edge-tts."""
    if not HAS_EDGE_TTS:
        print("ERROR: edge-tts not installed. Run: pip install edge-tts")
        return False
    
    try:
        communicate = edge_tts.Communicate(text, voice, pitch=pitch, rate=rate)
        await communicate.save(str(output_path))
        return True
    except Exception as e:
        print(f"  ERROR generating voiceover: {e}")
        return False


def generate_voiceover(text, output_path, voice="en-US-JennyNeural", pitch="+0Hz", rate="+0%"):
    """Synchronous wrapper for async voiceover generation."""
    return asyncio.run(generate_voiceover_async(text, output_path, voice, pitch, rate))


# ── VOICE CLONE SUPPORT ──────────────────────────────────────────────────────

def generate_with_clone(text, output_path, clone_model_path, voice_ref_path=None):
    """
    Generate voiceover using Coqui TTS XTTS voice cloning.
    
    Prerequisites:
        pip install TTS
    
    Args:
        text: Text to synthesize
        output_path: Output WAV path
        clone_model_path: Path to Coqui XTTS model
        voice_ref_path: Path to reference voice sample (30-60s WAV)
    """
    try:
        from TTS.api import TTS
        tts = TTS(model_path=clone_model_path, config_path=clone_model_path.replace(".pth", ".config.json"))
        
        if voice_ref_path and os.path.exists(voice_ref_path):
            tts.tts_to_file(text=text, file_path=str(output_path), speaker_wav=voice_ref_path)
        else:
            tts.tts_to_file(text=text, file_path=str(output_path))
        return True
    except ImportError:
        print("ERROR: TTS not installed. See references/voice-cloning-guide.md")
        return False
    except Exception as e:
        print(f"  ERROR in voice clone: {e}")
        return False


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate voiceover for whiteboard video")
    parser.add_argument("--script", required=True, help="Scene script JSON file")
    parser.add_argument("--voice", default="en-US-JennyNeural", help="Edge TTS voice ID")
    parser.add_argument("--output", default="audio", help="Output directory for audio files")
    parser.add_argument("--pitch", default="+0Hz", help="Pitch adjustment (+0Hz, -10Hz, +30Hz)")
    parser.add_argument("--rate", default="+0%", help="Speech rate adjustment (-20%, +30%)")
    parser.add_argument("--list-voices", action="store_true", help="List available voices")
    parser.add_argument("--clone-model", help="Path to Coqui XTTS model for voice cloning")
    parser.add_argument("--clone-ref", help="Reference voice sample WAV for cloning")
    parser.add_argument("--combine", action="store_true", help="Also generate combined narration file")
    
    args = parser.parse_args()
    
    if args.list_voices:
        list_voices()
        return
    
    if not HAS_EDGE_TTS and not args.clone_model:
        print("ERROR: edge-tts not installed!")
        print("Install with: pip install edge-tts")
        sys.exit(1)
    
    with open(args.script) as f:
        script = json.load(f)
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    scenes = script.get("scenes", [])
    total_clips = []
    
    print(f"🎤 Generating Voiceover")
    print(f"   Voice: {args.voice}")
    print(f"   Scenes: {len(scenes)}")
    if args.clone_model:
        print(f"   Clone Model: {args.clone_model}")
    print()
    
    for scene in scenes:
        scene_id = scene.get("id", "unknown")
        narration = scene.get("narration", "")
        duration = scene.get("duration_seconds", 10)
        
        if not narration.strip():
            print(f"  ⚠️  {scene_id}: No narration text, skipping")
            continue
        
        output_path = output_dir / f"{scene_id}.wav"
        
        print(f"  Generating: {scene_id} ({duration}s)")
        print(f"    Text: {narration[:80]}...")
        
        if args.clone_model:
            success = generate_with_clone(narration, output_path, args.clone_model, args.clone_ref)
        else:
            success = generate_voiceover(narration, output_path, args.voice, args.pitch, args.rate)
        
        if success:
            file_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
            print(f"    ✅ {output_path} ({file_size//1024} KB)")
            total_clips.append(str(output_path))
        else:
            print(f"    ❌ Failed")
        print()
    
    # Combine all clips into one narration file
    if args.combine and total_clips:
        combined_path = output_dir / "full-narration.wav"
        print(f"  Combining {len(total_clips)} clips...")
        
        try:
            from pydub import AudioSegment
            combined = AudioSegment.empty()
            for clip_path in total_clips:
                audio = AudioSegment.from_file(clip_path)
                combined += audio
            combined.export(str(combined_path), format="wav")
            print(f"    ✅ Combined: {combined_path}")
        except ImportError:
            # Fallback: use ffmpeg to concatenate
            concat_file = output_dir / "concat.txt"
            with open(concat_file, "w") as f:
                for clip_path in total_clips:
                    f.write(f"file '{clip_path}'\n")
            
            import subprocess
            subprocess.run([
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(concat_file),
                "-c", "copy", str(combined_path)
            ], capture_output=True)
            print(f"    ✅ Combined: {combined_path}")
    
    print("✅ Voiceover generation complete!")


if __name__ == "__main__":
    main()
