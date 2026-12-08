# Video 001 — The Riemann Hypothesis

## Active production

| What you need | Location |
| --- | --- |
| Current documentary narration | [editions/documentary/script.md](editions/documentary/script.md) |
| Current storyboard | [editions/documentary/storyboard.md](editions/documentary/storyboard.md) |
| Chapter preview videos | `previews/Chapter_01/Vn/`, `Chapter_02/Vn/`, etc. |
| Mathematical research | [Research report](research/research.md) and [source register](research/sources.yaml) |
| Animation source | `scenes/documentary/` |
| Narration cache and audio | `audio/` |
| Diagnostics and validation | `qa/generated/` |

Watch `Narration_and_Music.mp4` for the main review or `Narration_Only.mp4` for speech comparison. Historical prototypes and incomplete render runs are kept separately, not deleted. The numbered versions are run numbers, not approval status. Read each `latest.json` for the most recent validated output.

The original full-length script, storyboard and timing inputs live in `editions/legacy/`. The compact candidate lives in `editions/compact/`. The active production is `editions/documentary/`.

## Organize local previews

Stop render processes, then run from the repository root:

```bash
python -m pipeline.organize_previews 001
python -m pipeline.organize_previews 001 --apply
```

The first command is a dry run. Existing video bytes remain unchanged.


### Owner Preference: Clear Version Contents (2026-12-08)

Each documentary chapter Vn folder should expose the playable chapter videos immediately: `Narration_and_Music.mp4`, `Narration_Only.mp4`, `Animation_Only.mp4`. Group all recognized supporting files under `Production_Files/`, with `Scenes/` using descriptive names that retain stable IDs (e.g. `D11_Complex_Numbers`, `D12_Rotating_Arrows`), `Audio/` containing descriptive timed-narration files and combined WAVs, `Quality_Checks/` containing scene-boundary checks, and `Reports/` containing `Chapter_Report.json`, `Render_Results.json`, `Timing_Plan.json`, `Clip_Sequence.txt`. Do not change internal scene IDs, mathematical content, narration or video bytes to rename files. Future chapter previews write directly to this layout; existing numbered chapter versions migrate with `python -m pipeline.organize_chapter_files 001` (dry run) and `--apply` when no render is active. The migration updates known metadata paths and the latest report locator/checksum, rejects collisions, and leaves unknown files and historical audio/QA caches untouched. Completion checks recognize old and new report locations. Technical paths in historical render logs may retain the original locations. All earlier versioning and creative preferences remain in force.


### Owner Preference: Separate Active and Historical Source Files (2026-12-08)

The original full-length edition's 11 source, storyboard, timing, pacing, outline, transition and visual-direction files are now in `videos/001_riemann_hypothesis/editions/legacy/`; compact and documentary retain their separate edition folders. The shared research report, source register and recording-source audit are in `research/`. Their original bytes are preserved; the active documentary's canonical content, scene source and generated media are unchanged. Only README.md, video.yaml and theme.yaml remain as tracked loose files at the video-project root. Older validators remain usable through `pipeline.project.project_input` and `legacy_dir`, which also support old flat templates/fixtures, but do not fall back to stale loose files after a category is established. Use `python -m pipeline.validate_all 001` for active-edition checks by default; explicit older `--stage` commands and `--stage all` remain available for historical compatibility. `--stage documentary` checks the active narration/storyboard package without synthesis. Update path consumers and tests before moving any source; avoid duplicate root files. CI artifact extraction uses the relocated diagnostic preview directory. Existing local media, caches and user-created untracked files are not moved or deleted by this source-only migration. Earlier path references in historical logs and documentation may describe their former locations. This section supersedes earlier guidance to retain the original edition files loose at the video-project root.
