# Production workflow

Run commands from the repository root. See https://docs.manim.community/en/stable/installation.html for platform-specific Cairo, Pango and LaTeX requirements. Install Python dependencies with `python -m pip install -e ".[dev]"`. Dependency ranges are provisional; generate and commit a tested lockfile before reproducible production.

## New video
Run `python -m pipeline.create_video "Topic"`. This copies the template, allocates a stable ID and adds it to the catalogue.

## Planning and scenes
Maintain claim-level citations in research.md and sources.yaml. Draft script.md and storyboard.yaml before narration. Each beat includes a stable scene ID, estimated duration, visual intent, dependencies and status. Register a scene in video.yaml only once its Python source exists. Use separate files and classes; shared components must not depend on specific video projects.

## Rendering and checks
Run `python -m pipeline.validate 001`, `python -m pytest`, and `python -m pipeline.render 001 --scene s00 --preview`. Inspect preview frames manually before final rendering. Omit --preview for final-quality scene rendering. Record actual checks in the project's qa folder. Structural validation is not mathematical or visual validation.

## Future automation
Implement ElevenLabs generation and timestamp alignment after script approval; use cache keys derived from narration text, voice, configuration and source hashes. Implement final assembly with FFmpeg using verified scene/audio durations. Publishing remains manual until explicitly authorized. Do not add dummy scripts that report success.

## Data and assets
Keep code, small source data, source references and planning files in Git. Generated media stays local. Document rights and provenance for any asset. For large deliverables use separate storage with an explicit manifest. Never put keys in config or public files.
