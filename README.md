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

Starter status: scaffolding, validation, new-project creation and independent scene rendering are implemented. Narration generation, word alignment, cache invalidation, final assembly, publishing and finished pilot scenes are not implemented yet. The preview scene is a smoke test, not part of the final video.

This is a public repository. Never commit credentials, private material or generated media.
