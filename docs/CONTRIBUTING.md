# Contributing to Whiteboard Video Studio

Thank you for your interest! This project is built for the Filipino VA community and open-source education.

## Ways to Contribute

### 🎨 Add SVG Icons

The icon system is in `pipeline/create-whiteboard-animation.py`. Add new SVG icons by creating a `_svg_youricon()` function and registering it in the `icons` dictionary.

**Guidelines:**
- Use the same viewBox as the size parameter
- Use `fill="none"` with `stroke` for drawing compatibility
- Keep to 3-5 geometric shapes per icon
- Proportional stroke widths using viewBox-relative math

### 🗣️ Improve Voiceover

Submit patches to `pipeline/generate-voiceover.py` for:
- Better SSML markup for natural speech
- Support for more edge-tts voice configurations
- Improved audio normalization

### 🌍 Add Script Templates

Extend `pipeline/generate-script.py` with new templates in the `TOPIC_TEMPLATES` dictionary.

**Preferred topics:** Amazon PPC, VA skills, freelancing, Filipino online work

### 🐛 Report Bugs

Open an issue with:
1. Full command run (with `--draft` flag)
2. Error output
3. Your system info (Python version, OS)

### 📝 Improve Documentation

Docs live in `/docs/`. Improvements to clarity, examples, and translation are welcome.

## Development Setup

```bash
git clone https://github.com/your-username/whiteboard-video-studio.git
cd whiteboard-video-studio
python3 -m venv .venv-whiteboard
source .venv-whiteboard/bin/activate
pip install -r requirements.txt
```

## Code Style

- Python: PEP 8, 4-space indentation
- Shell: `set -euo pipefail`, consistent quoting
- Docs: Markdown, 80-char line wrapping

## Pull Request Process

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/amazing-thing`)
3. Commit your changes
4. Run a test: `bash run-pipeline.sh --topic "Test" --draft --output /tmp/test.mp4`
5. Push and open a PR

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Whiteboard Video Studio — Built with ❤️ for Filipino VAs**
