# Production workflow

Run commands from the repository root. See https://docs.manim.community/en/stable/installation.html for platform-specific Cairo, Pango and LaTeX requirements. Install Python dependencies with `python -m pip install -e ".[dev]"`. Dependency ranges are provisional; generate and commit a tested lockfile before reproducible production.

## New video
Run `python -m pipeline.create_video "Topic"`. This copies the template, allocates a stable ID and adds it to the catalogue.

## Planning and scenes
Maintain claim-level citations in research.md and sources.yaml. Draft script.md and storyboard.yaml before narration. Each beat includes a stable scene ID, estimated duration, visual intent, dependencies and status. Register a scene in video.yaml only once its Python source exists. Use separate files and classes; shared components must not depend on specific video projects.

## Rendering and checks
Run `python -m pipeline.validate 001`, `python -m pytest`, and `python -m pipeline.render 001 --scene s00 --preview`. Inspect preview frames manually before final rendering. Omit --preview for final-quality scene rendering. Record actual checks in the project's qa folder. Structural validation is not mathematical or visual validation.

## Future automation
Edge TTS generation is implemented; final video assembly with FFmpeg remains to be implemented using verified scene/audio durations. Publishing remains manual until explicitly authorized. Do not add dummy scripts that report success.

## Data and assets
Keep code, small source data, source references and planning files in Git. Generated media stays local. Document rights and provenance for any asset. For large deliverables use separate storage with an explicit manifest. Never put keys in config or public files.

## Narration generation

After script approval, use the same commands for every video ID:

```sh
python -m pipeline.generate_narration 001 --preview
python -m pipeline.generate_narration 001 --chapter ch01
python -m pipeline.generate_narration 001
```

The parser accepts a chapter ID line (`Chapter ID: \`ch01\``) followed by standalone narration start/end HTML comments. Only text inside those markers is sent to the online service. Each paragraph is synthesized separately with Ava Neural (+10 Hz), with reusable cache entries keyed by text, voice, pitch, rate, volume, boundary type and provider version. Identical paragraphs reuse identical speech, including when moved. Use `--force` to regenerate the selected scope.

FFmpeg decodes MP3 segments to 24 kHz mono PCM WAV for sample-counted assembly, inserting configurable paragraph/chapter pauses. WAV is the canonical timing reference. MP3 cache files and preview are local. Chapter and global timestamps are based on Edge service word boundaries and actual decoded audio sample lengths, not estimated reading speed. Word boundaries are service metadata, not independently forced-aligned transcript timings; check them against playback before final scene alignment. The 44-minute plan's deliberate visual holds are not inserted automatically.

Generated output remains in the ignored `audio/` directory, including timestamps. The tracked root `timestamps.json` remains a pending planning placeholder until storyboard alignment. Full generation rebuilds the global timeline; chapter-only generation leaves it unchanged, and the script/settings hashes identify stale outputs. A failed generation must be rerun before using the combined timeline. Internet access, FFmpeg and a functioning Edge speech service are required. No Azure or ElevenLabs key is used. Edge TTS is an unofficial client; verify Microsoft service terms for intended publishing use.

Offline regression tests exercise parsing, caching and sample-counted assembly with a fake provider. They do not prove live service availability. Listen to the real preview locally before committing to full generation.
