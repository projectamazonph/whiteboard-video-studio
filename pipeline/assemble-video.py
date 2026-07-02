#!/usr/bin/env python3
"""
Video Assembler for Whiteboard Training Videos.
Stitches rendered scenes, syncs audio, adds intro/outro,
background music, subtitles, and produces final MP4.
"""

import argparse, json, os, sys, subprocess, tempfile
from pathlib import Path

try:
    from moviepy import (
        VideoFileClip, AudioFileClip, concatenate_videoclips,
        concatenate_audioclips, CompositeAudioClip, TextClip, CompositeVideoClip
    )
    HAS_MOVIEPY = True
except ImportError:
    HAS_MOVIEPY = False


def ffmpeg_concat_scenes(scene_videos, output_path):
    """Concatenate scene videos using FFmpeg concat demuxer."""
    concat_file = output_path.with_suffix(".concat.txt")
    
    with open(concat_file, "w") as f:
        for vid_path in scene_videos:
            f.write(f"file '{os.path.abspath(vid_path)}'\n")
    
    result = subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(output_path)
    ], capture_output=True, text=True)
    
    concat_file.unlink()  # Cleanup
    
    if result.returncode != 0:
        print(f"  FFmpeg error: {result.stderr[-200:]}")
        return None
    return output_path


def ffmpeg_mux_audio(video_path, audio_path, output_path, audio_volume=1.0):
    """Mux audio track onto video using FFmpeg."""
    if audio_volume != 1.0:
        result = subprocess.run([
            "ffmpeg", "-y", "-i", str(video_path), "-i", str(audio_path),
            "-c:v", "copy", "-c:a", "aac",
            "-filter:a", f"volume={audio_volume}",
            "-shortest", str(output_path)
        ], capture_output=True, text=True)
    else:
        result = subprocess.run([
            "ffmpeg", "-y", "-i", str(video_path), "-i", str(audio_path),
            "-c:v", "copy", "-c:a", "aac",
            "-shortest", str(output_path)
        ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  FFmpeg audio mux error: {result.stderr[-200:]}")
        return None
    return output_path


def ffmpeg_add_background_music(video_path, music_path, output_path, music_volume=0.15):
    """Add background music at low volume using FFmpeg."""
    result = subprocess.run([
        "ffmpeg", "-y", "-i", str(video_path), "-i", str(music_path),
        "-filter_complex",
        f"[1:a]volume={music_volume}[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2",
        "-c:v", "copy", "-c:a", "aac", "-shortest",
        str(output_path)
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  FFmpeg bgm error: {result.stderr[-200:]}")
        return None
    return output_path


def ffmpeg_generate_subtitles(script, audio_dir, output_srt_path):
    """Generate SRT subtitle file from script narration and audio timing."""
    scenes = script.get("scenes", [])
    
    # Calculate running time to get subtitle timing
    current_time = 0.0
    
    with open(output_srt_path, "w") as f:
        subtitle_idx = 1
        
        for scene in scenes:
            narration = scene.get("narration", "")
            duration = scene.get("duration_seconds", 10)
            
            if not narration.strip():
                current_time += duration
                continue
            
            # Split narration into sentences for individual subtitles
            import re
            sentences = re.split(r'(?<=[.!?])\s+', narration)
            
            if not sentences:
                sentences = [narration]
            
            sentence_duration = duration / len(sentences)
            
            for sentence in sentences:
                if not sentence.strip():
                    continue
                    
                start = current_time
                end = current_time + sentence_duration
                
                start_ts = f"{int(start//3600):02d}:{int((start%3600)//60):02d}:{start%60:06.3f}".replace(".", ",")
                end_ts = f"{int(end//3600):02d}:{int((end%3600)//60):02d}:{end%60:06.3f}".replace(".", ",")
                
                f.write(f"{subtitle_idx}\n")
                f.write(f"{start_ts} --> {end_ts}\n")
                f.write(f"{sentence.strip()}\n\n")
                
                subtitle_idx += 1
                current_time += sentence_duration
    
    return output_srt_path


def ffmpeg_burn_subtitles(video_path, srt_path, output_path):
    """Burn subtitles into video."""
    result = subprocess.run([
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", f"subtitles={str(srt_path)}",
        "-c:a", "copy",
        str(output_path)
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  FFmpeg subtitle burn error: {result.stderr[-200:]}")
        return None
    return output_path


def ffmpeg_create_intro(output_path, brand_title="Project Amazon PH", duration=4):
    """Create a simple intro card using FFmpeg."""
    # Simple colored intro with title text
    w, h = 1920, 1080
    result = subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=#1A1A2E:s={w}x{h}:d={duration}",
        "-vf", f"drawtext=text='{brand_title}':fontcolor=#FF6B35:fontsize=72:x=(w-text_w)/2:y=(h-text_h)/2:enable='between(t,0,{duration})':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "-c:v", "libx264", "-preset", "ultrafast",
        str(output_path)
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  Intro generation error: {result.stderr[-200:]}")
        return None
    return output_path


def ffmpeg_create_outro(output_path, message="Master Your PPC Journey", duration=4):
    """Create a simple outro card using FFmpeg."""
    w, h = 1920, 1080
    canvas_color = "#1A1A2E"
    text_color = "#FF6B35"
    
    result = subprocess.run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c={canvas_color}:s={w}x{h}:d={duration}",
        "-vf", 
        f"drawtext=text='{message}':fontcolor={text_color}:fontsize=56:x=(w-text_w)/2:y=(h-text_h)/2-40:enable='between(t,0,{duration})':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf,"
        f"drawtext=text='Project Amazon PH':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=(h-text_h)/2+40:enable='between(t,0,{duration})':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "-c:v", "libx264", "-preset", "ultrafast",
        str(output_path)
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  Outro generation error: {result.stderr[-200:]}")
        return None
    return output_path


# ── FINAL ENCODE ─────────────────────────────────────────────────────────────

def ffmpeg_final_encode(input_path, output_path, bitrate="8M"):
    """Final encode with quality settings."""
    result = subprocess.run([
        "ffmpeg", "-y", "-i", str(input_path),
        "-c:v", "libx264", "-preset", "medium",
        "-b:v", bitrate, "-maxrate", bitrate, "-bufsize", f"{int(bitrate.replace('M',''))*2}M",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        str(output_path)
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  Final encode error: {result.stderr[-200:]}")
        return None
    return output_path


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Assemble whiteboard video scenes into final MP4")
    parser.add_argument("--scenes", required=True, help="Scene script JSON file")
    parser.add_argument("--video-dir", default="whiteboard_output", help="Directory with rendered scene videos")
    parser.add_argument("--audio-dir", default="audio", help="Directory with voiceover audio files")
    parser.add_argument("--output", default="final-video.mp4", help="Output video file")
    parser.add_argument("--music", help="Background music file (optional)")
    parser.add_argument("--music-volume", type=float, default=0.15, help="Background music volume (0-1)")
    parser.add_argument("--no-subtitles", action="store_true", help="Skip subtitle generation")
    parser.add_argument("--no-intro", action="store_true", help="Skip intro card")
    parser.add_argument("--no-outro", action="store_true", help="Skip outro card")
    parser.add_argument("--brand-title", default="Project Amazon PH", help="Brand name for intro/outro")
    parser.add_argument("--bitrate", default="8M", help="Video bitrate (e.g., 5M, 8M, 12M)")
    
    args = parser.parse_args()
    
    with open(args.scenes) as f:
        script = json.load(f)
    
    scenes = script.get("scenes", [])
    video_dir = Path(args.video_dir)
    audio_dir = Path(args.audio_dir)
    
    print("🎞️  Assembling Whiteboard Video")
    print(f"   Output: {args.output}")
    print()
    
    # Step 1: Locate scene videos
    scene_videos = []
    for scene in scenes:
        scene_id = scene.get("id", "unknown")
        video_path = video_dir / f"{scene_id}.mp4"
        if video_path.exists():
            scene_videos.append(str(video_path))
        else:
            print(f"  ⚠️  Missing video: {video_path}")
    
    if not scene_videos:
        print("❌ No scene videos found!")
        sys.exit(1)
    
    print(f"  Found {len(scene_videos)} scene videos")
    
    # Use temp directory for intermediate files
    temp_dir = Path(tempfile.mkdtemp(prefix="whiteboard_"))
    
    # Step 2: Concatenate scene videos
    print("  Concatenating scenes...")
    concat_path = temp_dir / "scenes_concat.mp4"
    
    if HAS_MOVIEPY:
        clips = [VideoFileClip(v) for v in scene_videos]
        final = concatenate_videoclips(clips, method="chain")
        final.write_videofile(str(concat_path), codec="libx264", audio_codec="aac",
                              preset="medium", logger=None)
        for c in clips:
            c.close()
    else:
        concat_path = ffmpeg_concat_scenes(scene_videos, concat_path)
    
    if not concat_path or not os.path.exists(concat_path):
        print("❌ Failed to concatenate scenes")
        sys.exit(1)
    
    # Step 3: Add voiceover
    print("  Syncing voiceover audio...")
    
    # Check for per-scene audio files
    scene_audios = []
    for scene in scenes:
        scene_id = scene.get("id", "unknown")
        audio_path = audio_dir / f"{scene_id}.wav"
        if audio_path.exists():
            scene_audios.append(str(audio_path))
    
    # Also check for combined full narration
    full_narration = audio_dir / "full-narration.wav"
    
    audio_path = concat_path
    if scene_audios and len(scene_audios) == len(scene_videos):
        # We have per-scene audio — concat them
        print(f"  Found {len(scene_audios)} scene audio files")
        
        if HAS_MOVIEPY:
            audio_clips = [AudioFileClip(a) for a in scene_audios]
            combined_audio = concatenate_audioclips(audio_clips)
            
            video = VideoFileClip(str(concat_path))
            if combined_audio.duration < video.duration:
                # Pad with silence
                silence_duration = video.duration - combined_audio.duration
                from moviepy import AudioClip
                silence = AudioClip(lambda t: 0, duration=silence_duration)
                combined_audio = concatenate_audioclips([combined_audio, silence])
            video = video.with_audio(combined_audio)
            
            audio_path = temp_dir / "with_audio.mp4"
            video.write_videofile(str(audio_path), codec="libx264", audio_codec="aac",
                                  preset="medium", logger=None)
            video.close()
            for c in audio_clips:
                c.close()
        else:
            # Use ffmpeg to concat audio
            audio_concat = temp_dir / "scene_audio_concat.wav"
            audio_list = temp_dir / "audio_list.txt"
            with open(audio_list, "w") as f:
                for a in scene_audios:
                    f.write(f"file '{os.path.abspath(a)}'\n")
            
            subprocess.run([
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(audio_list), "-c", "copy",
                str(audio_concat)
            ], capture_output=True)
            
            audio_path = ffmpeg_mux_audio(concat_path, audio_concat, temp_dir / "with_audio.mp4")
    elif full_narration.exists():
        print(f"  Found combined narration: {full_narration}")
        audio_path = ffmpeg_mux_audio(concat_path, full_narration, temp_dir / "with_audio.mp4")
    
    # Step 4: Add background music
    if args.music and os.path.exists(args.music):
        print(f"  Adding background music: {args.music}")
        music_path = ffmpeg_add_background_music(
            audio_path, args.music,
            temp_dir / "with_bgm.mp4",
            args.music_volume
        )
        if music_path:
            audio_path = music_path
    
    # Step 5: Add intro/outro
    if not args.no_intro:
        print("  Creating intro card...")
        intro_path = ffmpeg_create_intro(temp_dir / "intro.mp4", args.brand_title)
        if intro_path:
            all_clips = [str(intro_path)]
            if os.path.exists(str(audio_path)):
                all_clips.append(str(audio_path))
            
            if HAS_MOVIEPY:
                clips_list = [VideoFileClip(c) for c in all_clips]
                combined = concatenate_videoclips(clips_list, method="chain")
                intro_result = temp_dir / "with_intro.mp4"
                combined.write_videofile(str(intro_result), codec="libx264", audio_codec="aac",
                                        preset="medium", logger=None)
                for c in clips_list:
                    c.close()
                audio_path = intro_result
    
    if not args.no_outro:
        print("  Creating outro card...")
        outro_path = ffmpeg_create_outro(temp_dir / "outro.mp4", "Master Your PPC Journey")
        if outro_path:
            all_clips = [str(audio_path), str(outro_path)]
            if HAS_MOVIEPY:
                clips_list = [VideoFileClip(c) for c in all_clips]
                combined = concatenate_videoclips(clips_list, method="chain")
                outro_result = temp_dir / "with_outro.mp4"
                combined.write_videofile(str(outro_result), codec="libx264", audio_codec="aac",
                                        preset="medium", logger=None)
                for c in clips_list:
                    c.close()
                audio_path = outro_result
    
    # Step 6: Generate subtitles
    if not args.no_subtitles:
        print("  Generating subtitles...")
        srt_path = Path(args.output).with_suffix(".srt")
        ffmpeg_generate_subtitles(script, audio_dir, srt_path)
        print(f"    Subtitles: {srt_path}")
        
        # Optionally burn subtitles
        if False:  # Set to True to hardcode subtitles
            subbed = ffmpeg_burn_subtitles(audio_path, srt_path, temp_dir / "subbed.mp4")
            if subbed:
                audio_path = subbed
    
    # Step 7: Final encode
    print("  Final encoding...")
    output_path = Path(args.output)
    result = ffmpeg_final_encode(audio_path, output_path, args.bitrate)
    
    # Cleanup temp
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)
    
    if result:
        file_size = os.path.getsize(output_path)
        duration = script.get("total_duration_seconds", 0)
        print(f"\n✅ Video complete!")
        print(f"   📁 {output_path} ({file_size / 1024 / 1024:.1f} MB)")
        print(f"   ⏱️  ~{duration//60}m {duration%60}s")
        print(f"   🎭 {len(scenes)} scenes")
    else:
        print("\n❌ Assembly failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
