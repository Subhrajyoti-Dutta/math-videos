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

## Saved validation commands

Run from the root with the existing virtual environment active:

```sh
python -m pipeline.validate_all 001
python -m pipeline.validate_all 001 --stage narration
python -m pipeline.validate_all 001 --stage render --scene s00 --frames
```

The full command checks environment (including configured font and MathTex), project manifests, script/source IDs, regression tests, an existing preview, and generated narration. Use `--stage environment`, `project`, `content`, `tests`, `render`, or `narration` for individual checks. Add `--render` only to explicitly generate a fresh preview; `--frames` extracts files for manual review. All stages report failures with nonzero exit codes. A full run before media generation is expected to fail on missing media. Local reports are saved to `videos/<project>/qa/generated/validation_report.json` (ignored by Git). Each validator is also directly runnable as `python -m pipeline.validate_environment`, `python -m pipeline.validate_content 001`, `python -m pipeline.validate_render 001 --scene s00`, or `python -m pipeline.validate_narration 001`. Narration checks require the original local segment cache and compare PCM data, timestamps, current script/settings hashes and durations. No TTS request is sent. Structural checks do not replace listening, visual review or source-content verification. A legacy provisional storyboard mismatch is a warning until storyboard production.

## Discovery-led visual planning

For narration-aligned videos, `python -m pipeline.validate_all 001 --stage storyboard` checks local generated timestamps against the tracked storyboard and choreography; the full validator includes this stage automatically. Content validation also checks revised choreography coverage without audio. Read the video's `visual_direction.md` before implementing scenes. Prototype important visual relationships and inspect rendered clips before scaling to the whole video.

## Configurable rendering profiles

`config/rendering.yaml` is the single source of truth for pipeline renders. `resolution: 2160` means 3840×2160 (UHD); width is derived from the exact 16:9 ratio. Change only the vertical resolution to 720, 1080, 1440, 2160, etc.; positive multiples of 18 keep both dimensions even. The final default is 60fps. Preview defaults to 960×540 at 30fps, separately configurable. No Manim quality preset overrides these settings.

```sh
python -m pipeline.render 001 --scene s00 --preview
python -m pipeline.render 001 --scene s00 --preview --resolution 1080 --fps 60
python -m pipeline.render 001 --scene s00
python -m pipeline.validate_all 001 --stage render --scene s00 --render
python -m pipeline.validate_all 001 --stage render --scene s00 --final --render
```

Per-invocation overrides do not edit the configuration. Both render and validation accept `--resolution` and `--fps`; pass matching overrides to validate an overridden profile. Output lives under `previews/<scene>/<width>x<height>_<fps>fps_<renderer>/` or `renders/<scene>/<profile>/`, with Manim's nested output structure. Older preview folders remain untouched; render the new profile once before validating it. Validators check exact ffprobe dimensions and frame rate, positive duration and decode integrity. Use the pipeline rather than direct Manim calls for the configured profile. No media or audio regeneration happens without an explicit request.

Keep layout in the same logical frame (height 8, width 128/9), not physical pixels; use `shared.core.layout.normalized_point` and `place_in_box` for anchor placements. Compute animation durations in seconds; quantize only when assembling frames at the actual profile fps. Raster assets and final text readability still require visual review at the chosen resolution.
