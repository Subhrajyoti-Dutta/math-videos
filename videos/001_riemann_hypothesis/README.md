# Video 001 — The Riemann Hypothesis

## Active production

| What you need | Location |
| --- | --- |
| Current documentary narration | [editions/documentary/script.md](editions/documentary/script.md) |
| Current storyboard | [editions/documentary/storyboard.md](editions/documentary/storyboard.md) |
| Chapter preview videos | `previews/Chapter_01/Vn/`, `Chapter_02/Vn/`, etc. |
| Mathematical research | [research.md](research.md) and [sources.yaml](sources.yaml) |
| Animation source | `scenes/documentary/` |
| Narration cache and audio | `audio/` |
| Diagnostics and validation | `qa/generated/` |

Watch `Narration_and_Music.mp4` for the main review or `Narration_Only.mp4` for speech comparison. Historical prototypes and incomplete render runs are kept separately, not deleted. The numbered versions are run numbers, not approval status. Read each `latest.json` for the most recent validated output.

The root-level legacy script, storyboard and timing files remain required by earlier edition pipelines. The active edition is `editions/documentary/`, not the root-level script.

## Organize local previews

Stop render processes, then run from the repository root:

```bash
python -m pipeline.organize_previews 001
python -m pipeline.organize_previews 001 --apply
```

The first command is a dry run. Existing video bytes remain unchanged.
