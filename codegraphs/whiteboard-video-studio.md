# whiteboard-video-studio - Code Dependency Graph
```mermaid
graph TD
    N0["README.md"]
    N1["requirements.txt"]
    N2["src/__init__.py"]
    N3["src/generator.py"]
    N4["src/renderer.py"]
    N5["src/audio_sync.py"]
    N6["src/exporter.py"]
    N7["src/config.py"]
    N8["src/utils.py"]
    N9["pipeline/stages.py"]
    N10["pipeline/preset_brand.json"]
    N11["pipeline/preset_whiteboard.json"]
    N12["docs/pipeline.md"]
    N13["docs/rendering.md"]
    N14["brand/"]
    N15["examples/"]
    N16[".env.example"]
    N17[".gitignore"]
    N0 --> N1
    N0 --> N2
    N2 --> N3
    N2 --> N4
    N2 --> N5
    N2 --> N6
    N2 --> N7
    N3 --> N8
    N4 --> N8
    N5 --> N8
    N6 --> N8
    N0 --> N9
    N0 --> N10
    N0 --> N11
    N0 --> N12
    N0 --> N13
    N0 --> N14
    N0 --> N15
    N0 --> N16
    N0 --> N17
```