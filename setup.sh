#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Whiteboard Video Studio — Automated Setup
# ═══════════════════════════════════════════════════════════════════════════════
set -euo pipefail

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║   Whiteboard Video Studio — Setup                           ║"
echo "╚══════════════════════════════════════════════════════════════╝"

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$REPO_DIR/.venv-whiteboard"

# Step 1: System packages
echo ""
echo "━━━ System Dependencies ───────────────────────────────────────"
if command -v ffmpeg &>/dev/null; then
    echo "  ✅ ffmpeg: $(ffmpeg -version 2>&1 | head -1 | cut -d' ' -f1-3)"
else
    echo "  Installing ffmpeg..."
    sudo apt-get install -y ffmpeg
fi

# Step 2: Python virtual environment
echo ""
echo "━━━ Python Virtual Environment ─────────────────────────────────"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo "  ✅ Created .venv-whiteboard"
else
    echo "  ✅ .venv-whiteboard already exists"
fi

# Step 3: Python packages
echo ""
echo "━━━ Python Packages ───────────────────────────────────────────"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip -q
pip install -r "$REPO_DIR/requirements.txt" -q
echo "  ✅ All packages installed"

# Step 4: Verify
echo ""
echo "━━━ Verification ──────────────────────────────────────────────"
python3 -c "
import edge_tts; print('  ✅ edge-tts:', edge_tts.__name__)
from PIL import Image; print('  ✅ Pillow:', Image.__version__)
import moviepy; print('  ✅ moviepy:', moviepy.__version__)
import cv2; print('  ✅ OpenCV:', cv2.__version__)
import subprocess; r = subprocess.run(['ffmpeg', '-version'], capture_output=True)
print('  ✅ ffmpeg:', r.stdout.decode().split()[2])
"

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  ✅ Setup Complete                                          ║"
echo "║                                                             ║"
echo "║  Activate: source .venv-whiteboard/bin/activate             ║"
echo "║  Run:      bash run-pipeline.sh --topic \"Your Topic\"        ║"
echo "╚══════════════════════════════════════════════════════════════╝"
