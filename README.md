# Math Videos

A Manim Community production workspace for intuitive mathematical explanations.

## Quick start

1. Read [AGENTS.md](AGENTS.md) and [docs/workflow.md](docs/workflow.md).
2. Install Python 3.11+, Manim's system dependencies, FFmpeg and a LaTeX distribution.
3. From the repository root:

```sh
python -m venv .venv
# Activate the virtual environment before installing:
python -m pip install -e ".[dev]"
python -m pytest
python -m pipeline.validate
python -m pipeline.render 001 --scene s00 --preview
python -m pipeline.create_video "Goldbach Conjecture"
```

Project catalogue: [videos/index.yaml](videos/index.yaml). The first project is [001_riemann_hypothesis](videos/001_riemann_hypothesis).

## Architecture

- config: shared visual, render and narration defaults
- shared: reusable mathematics, scenes, layout and animation primitives
- pipeline: production commands and project validation
- templates: standard new-video scaffold
- videos: independent projects with sources, script, storyboard and scenes
- assets: shared licensed source assets
- tests: regression tests
- docs: production workflow and component conventions

Starter status: scaffolding, validation, new-project creation, independent scene rendering and the Edge TTS narration pipeline are implemented. Narration uses a local content-addressed cache and service word-boundary metadata. Final video assembly, publishing and finished pilot scenes are not implemented yet. The preview scene is a smoke test, not part of the final video.

This is a public repository. Never commit credentials, private material or generated media.

## Narration

Use the existing Python virtual environment. Install updated dependencies once, then try the short preview:

```sh
python -m pip install -e ".[dev]"
python -m pipeline.generate_narration 001 --preview
python -m pipeline.generate_narration 001 --chapter ch01
python -m pipeline.generate_narration 001
```

Preview: `videos/001_riemann_hypothesis/audio/preview.mp3`.
Chapter audio: `audio/ch01/narration.wav`; full narration: `audio/narration_full.wav`.
Actual global word-boundary metadata: `audio/timestamps.json` (local and ignored).
Voice defaults: [config/narration.yaml](config/narration.yaml).
See [docs/workflow.md](docs/workflow.md) for caching, timing caveats and service requirements.
