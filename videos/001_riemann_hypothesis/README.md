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


### Owner Preference: Clear Version Contents (2026-12-08)

Each documentary chapter Vn folder should expose the playable chapter videos immediately: `Narration_and_Music.mp4`, `Narration_Only.mp4`, `Animation_Only.mp4`. Group all recognized supporting files under `Production_Files/`, with `Scenes/` using descriptive names that retain stable IDs (e.g. `D11_Complex_Numbers`, `D12_Rotating_Arrows`), `Audio/` containing descriptive timed-narration files and combined WAVs, `Quality_Checks/` containing scene-boundary checks, and `Reports/` containing `Chapter_Report.json`, `Render_Results.json`, `Timing_Plan.json`, `Clip_Sequence.txt`. Do not change internal scene IDs, mathematical content, narration or video bytes to rename files. Future chapter previews write directly to this layout; existing numbered chapter versions migrate with `python -m pipeline.organize_chapter_files 001` (dry run) and `--apply` when no render is active. The migration updates known metadata paths and the latest report locator/checksum, rejects collisions, and leaves unknown files and historical audio/QA caches untouched. Completion checks recognize old and new report locations. Technical paths in historical render logs may retain the original locations. All earlier versioning and creative preferences remain in force.
