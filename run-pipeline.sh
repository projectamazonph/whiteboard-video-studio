#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Whiteboard Video Pipeline — One-Command Video Generation
# ═══════════════════════════════════════════════════════════════════════════════
# Usage: bash run-pipeline.sh --topic "Topic" [options]
#
# Options:
#   --topic    TITLE       Video topic or title (required)
#   --voice    VOICE_ID    Edge TTS voice (default: en-US-JennyNeural)
#   --output   FILE        Output filename (default: final-video.mp4)
#   --draft                Draft quality (854x480, faster)
#   --music    FILE        Background music file path
#   --no-intro             Skip intro card
#   --no-outro             Skip outro card
#   --no-subs              Skip subtitle generation
#   --keep                 Keep intermediate files
#   --help                 Show this help
# ═══════════════════════════════════════════════════════════════════════════════

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Defaults
VOICE="en-US-JennyNeural"
OUTPUT="final-video.mp4"
DRAFT=""
MUSIC=""
NO_INTRO=""
NO_OUTRO=""
NO_SUBS=""
KEEP_FILES=""
TOPIC=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case "$1" in
        --topic)      TOPIC="$2"; shift 2 ;;
        --voice)      VOICE="$2"; shift 2 ;;
        --output)     OUTPUT="$2"; shift 2 ;;
        --draft)      DRAFT="--draft"; shift ;;
        --music)      MUSIC="$2"; shift 2 ;;
        --no-intro)   NO_INTRO="--no-intro"; shift ;;
        --no-outro)   NO_OUTRO="--no-outro"; shift ;;
        --no-subs)    NO_SUBS="--no-subtitles"; shift ;;
        --keep)       KEEP_FILES="yes"; shift ;;
        --help)       head -30 "$0" | grep -E "^#" | sed 's/^# \?//'; exit 0 ;;
        *) echo "❌ Unknown option: $1"; exit 1 ;;
    esac
done

if [[ -z "$TOPIC" ]]; then
    echo "❌ ERROR: --topic is required"
    echo "Usage: bash run-pipeline.sh --topic \"Topic Name\" [options]"
    echo "Try:   bash run-pipeline.sh --help"
    exit 1
fi

# Check venv
if [[ -z "${VIRTUAL_ENV:-}" ]]; then
    if [[ -d "$SCRIPT_DIR/.venv-whiteboard" ]]; then
        source "$SCRIPT_DIR/.venv-whiteboard/bin/activate"
    else
        echo "⚠️  No virtual environment found. Run setup.sh first."
        echo "   Or activate manually: source .venv-whiteboard/bin/activate"
        exit 1
    fi
fi

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║       Whiteboard Video Studio — Pipeline                    ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Topic:   $TOPIC"
echo "Voice:   $VOICE"
echo "Output:  $OUTPUT"
echo "Draft:   $([[ -n "$DRAFT" ]] && echo "YES" || echo "no")"
echo ""

WORKDIR=".whiteboard-temp"
mkdir -p "$WORKDIR"/{audio,video}
trap '[[ -z "$KEEP_FILES" ]] && rm -rf "$WORKDIR"' EXIT

# ── Phase 1: Generate Script ─────────────────────────────────────────────
echo ""
echo "━━━ Phase 1: Script Generation ─────────────────────────────────"
python3 "$SCRIPT_DIR/pipeline/generate-script.py" \
    --topic "$TOPIC" \
    --output "$WORKDIR/scenes.json"

# ── Phase 2: Voiceover ──────────────────────────────────────────────────
echo ""
echo "━━━ Phase 2: Voiceover ──────────────────────────────────────────"
python3 "$SCRIPT_DIR/pipeline/generate-voiceover.py" \
    --script "$WORKDIR/scenes.json" \
    --voice "$VOICE" \
    --output "$WORKDIR/audio" \
    --combine

# ── Phase 3: Scene Rendering ────────────────────────────────────────────
echo ""
echo "━━━ Phase 3: Whiteboard Rendering ───────────────────────────────"
python3 "$SCRIPT_DIR/pipeline/create-whiteboard-animation.py" \
    --script "$WORKDIR/scenes.json" \
    --output "$WORKDIR/video" \
    $DRAFT

# ── Phase 4: Assembly ───────────────────────────────────────────────────
echo ""
echo "━━━ Phase 4: Assembly & Encoding ─────────────────────────────────"
ARGS=""
[[ -n "$MUSIC" ]]    && ARGS="$ARGS --music $MUSIC"
[[ -n "$NO_INTRO" ]] && ARGS="$ARGS --no-intro"
[[ -n "$NO_OUTRO" ]] && ARGS="$ARGS --no-outro"
[[ -n "$NO_SUBS" ]]  && ARGS="$ARGS --no-subtitles"

python3 "$SCRIPT_DIR/pipeline/assemble-video.py" \
    --scenes "$WORKDIR/scenes.json" \
    --video-dir "$WORKDIR/video" \
    --audio-dir "$WORKDIR/audio" \
    --output "$OUTPUT" \
    --brand-title "Whiteboard Video Studio" \
    $ARGS

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║   ✅  VIDEO COMPLETE                                       ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "📁 $OUTPUT"
ls -lh "$OUTPUT"
echo ""
