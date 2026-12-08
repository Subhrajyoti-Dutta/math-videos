# Math Videos

A Manim Community production workspace for intuitive mathematical explanations.

## Quick start

1. Read [PROJECT_PREFERENCES.md](PROJECT_PREFERENCES.md), [AGENTS.md](AGENTS.md), [project handoff](docs/PROJECT_HANDOFF.md) and [docs/workflow.md](docs/workflow.md). Claude uses the same preferences through [CLAUDE.md](CLAUDE.md).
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

## Shared visual design and parallel rendering

Video 001 uses its tracked `theme.yaml` override (declared by `theme_file` in video.yaml). The global defaults remain reusable. All render subprocesses receive the selected theme path explicitly. Use `shared.components.visuals` for text, semantic equation coloring, tiles, axes and normalized panels; `MathScene` or `MovingMathScene` for matching theme and camera background. The project palette is taken directly from the storyboard. QA01 and QA02 are visual calibration scenes only; they are not final documentary content.

Default parallelism is `workers: 8` in config/rendering.yaml. `threads_per_worker: 1` caps common numerical-library thread pools per batch renderer; it does not cap all encoder or system threads. The bounded queue launches one independent Manim subprocess per scene, isolates scene/profile media directories, and locks each destination against simultaneous writers. Batch reports and per-scene logs are stored in qa/generated/batch-*. A failed job is recorded and makes the batch command exit nonzero; other jobs finish. The batch validates exact encoded resolution/fps with ffprobe; use the existing render validator for full decode and frame extraction. No final video assembly or content-aware skip of already rendered scenes is implemented.

```sh
python -m pipeline.render_batch 001 --scenes qa01 qa02 --preview
python -m pipeline.render_batch 001 --scenes qa01 qa02 --preview --workers 2
python -m pipeline.validate_render 001 --scene qa01 --frames
python -m pipeline.validate_render 001 --scene qa02 --frames
# Once production scenes exist:
python -m pipeline.render_batch 001 --all
```

`--all` selects registered production scenes only, never diagnostics or unimplemented storyboard IDs. Explicit `--scenes` also accepts diagnostics. `--workers`, `--resolution` and `--fps` override settings for a single batch; the config remains unchanged. Eight 4K60 renderers may require substantial RAM/CPU and disk space; benchmark on the target machine and reduce workers if necessary. Single-scene commands remain supported. Parallel execution currently targets Fedora/Linux (POSIX file locks). Before making more scenes, inspect both visual calibration clips at preview and target resolution.

## Exact frame-rate normalization

Manim's concatenated MP4s may have tiny timestamp rounding errors despite rendering at the configured fps. The pipeline checks the packet presentation/decode grid and duration, and automatically remuxes only safe subframe discrepancies to exact CFR without re-encoding. It checks every encoded packet hash and frame order before replacing a file atomically. Larger drift, missing/duplicate frames, incorrect resolution, audio streams or changed payloads fail instead of being silently repaired. The existing validators still require exact fps. To repair already-rendered clips without re-rendering:

```sh
python -m pipeline.normalize_render 001 --scenes qa01 qa02 --preview
```

This works on the current selected profile. Use matching resolution/fps overrides if needed. No original narration or Manim partial caches are changed.

## Deterministic transition engine

`shared.core.anchors` defines fresh ordered semantic object compositions, camera poses, state digests and recorded entry/exit metadata. Use the same factory on both sides of a boundary, and `shared.animations.transitions.morph_to_anchor` to transform matching IDs (or explicitly split, merge, or fade objects). Unmapped or duplicate object identities are rejected. Install the canonical state after motion; record the actual settled entry/exit state, then wait using the storyboard budget. Diagnostic QA03→QA04 uses prime tiles moving to their true number-line locations, then builds an exact staircase. It is not production s05→s06. No live object or shared mutable state crosses subprocesses.

```sh
python -m pipeline.render_batch 001 --scenes qa03 qa04 --preview
python -m pipeline.validate_transition 001 --from qa03 --to qa04
```

The validator compares saved state digests, exact profile and the last/first three decoded frames, using conservative pixel difference thresholds for codec noise. It saves six boundary PNGs and a JSON report locally. Add `--final` for final-profile comparison; use matching overrides. It tests a **settled** handoff, not arbitrary moving cuts, and cannot certify aesthetic quality. Review both clips in sequence. Production anchors still need explicit factories and rendered QA; all 40 plans remain plans.

Manim container-duration metadata can differ from a valid packet grid by up to one frame. Repair permits that discrepancy only if all actual packet indices are contiguous and near the exact grid; after lossless remux every packet timestamp, payload and stream duration must be exact. QA02 uses frame-grid-friendly calibration durations. Failed batch jobs now print their actual error.

## Mathematical datasets

Video 001 has a tracked `data/computation.yaml` defining the numerical plot inputs. Run:

```sh
python -m pipeline.math_data 001 --generate
python -m pipeline.validate_all 001 --stage math
```

The dataset is a compressed NPZ in ignored data/generated/, keyed by settings, numerical library versions and code hashes. It is generated under a lock, checked, and atomically published. It contains exact prime indices and jump locations, floating-point logarithmic weights, sampled prime trends/residuals, Ulam spiral coordinates, high-precision decimal zero coordinates, complex map paths, partial sum paths, real pair corrections and explicit-formula truncations. The exact weighted staircase is computed independently of the zero sum. The reconstruction domain is x=2…60 and default truncations are 0,1,5,20,50 conjugate pairs. Finite reconstruction is not an exact staircase or proof of RH. GUE comparison is a seeded illustrative sample. All values are resolution independent. Path samples are finite approximations, not a full analytic map; avoid pole crossings. Use `pipeline.math_data.load_bundle(root)` from future scene implementations after preparation, never generate inside render workers. The loader checks identity and every array hash, and returns read-only arrays. Reuse a single bundle for the opening, climax and finale. The validator uses independent arithmetic factorization, numerical residuals and high-precision complex sums at selected samples. Full human mathematical and visual review remains required. Existing narration and storyboard remain unchanged.

## Frame-accurate narration scheduling

`shared.core.timing` compiles absolute storyboard boundaries into integer frame schedules at the selected fps. Round cumulative boundaries (half-up), not individual scene lengths; the 44-minute timeline has exactly 79,200 frames at 30fps or 158,400 at 60fps. Each scene is independent of render order and resolution. Cue IDs are stable `segment_id:cue:index` (1-based), with segment start/first-word/end, shot windows and transition start/settle/end. No timestamps are invented. The schedule can be exported without local audio; `--check-source` verifies the actual local timestamps before production.

Use `ScheduledMathScene.animate_timed(clock)`, `clock.wait_until(event)`, `clock.play_at(event,frames,...)`, `clock.play_until(event,...)` or `clock.action_until(event,callback)` for a single timed transition. Do not mix unscheduled play/wait. The engine verifies actual Cairo frame-clock advances, all required word cues and exact encoded packet counts, with per-scene timing reports. A cue marks an animation start or completed change according to choreography; a rendered frame at the landing requires a subsequent hold. Timed scenes disable Manim partial caching because cache hits use nominal durations; output remains isolated by profile. This is a conservative correctness choice pending frame-count-aware caching. The final resolution/fps and parallel worker settings are unchanged.

```sh
python -m pipeline.validate_all 001 --stage timing --final
python -m pipeline.render 001 --scene qa05 --preview
python -m pipeline.timing_plan 001 --scene qa05 --check-source --audio-preview
```

QA05 is a 13.1s diagnostic excerpt of S12, using three existing narration cues, not final S12. The optional audio-preview operation validates the original timestamps and muxes the corresponding source PCM slice into a separate video without re-encoding its video stream. It preserves source samples and pads only where needed; refuses truncation. CI has no private narration, so tests the silent diagnostic at 30 and 60fps. Audio alignment and artistic quality need actual playback. Full narration assembly and all production scenes remain later work.

## Persistent owner preferences and pacing prototype

Read PROJECT_PREFERENCES.md, AGENTS.md, CLAUDE.md and docs/PROJECT_HANDOFF.md when resuming from another assistant. Keep the brief and handoff current. The selected narrator preference is sample 08 Andrew (-5Hz, -8%); production narration.yaml is deliberately unchanged pending pacing approval and full retiming.

```sh
python -m pipeline.preview_pacing 001
vlc videos/001_riemann_hypothesis/audio/pacing_preview/latest.m3u
```

The preview resolves the exact Andrew voice from the successful local sample 08 audition report; if that report was overwritten, pass --voice with the actual ShortName you heard, never guess. It synthesizes the first three paragraphs as seven intentional thought groups, reuses the same decoded PCM for both versions, measures estimated natural gaps using TTS word boundaries and adds only the required extra silence. The proposed targets live in config/pacing.yaml, and group choices in video-specific pacing_preview.yaml. Output contains comparison and paced WAVs, measured shifted word timings and local report. This is diagnostic, not full production alignment.

To hear music, use a local licensed/original instrumental track at least as long as the preview:

```sh
python -m pipeline.preview_pacing 001 --music /path/to/track.mp3 --music-rights "Source and permission/attribution details"
```

The optional mix preserves speech duration and uses speech-relative RMS gain, smooth ducking, fades and peak headroom. It is an initial audition mix, not mastered loudness; music rights are recorded from the operator, not independently verified. No track is included or selected. Source narration and storyboard are untouched. Full script pacing, Andrew regeneration, retiming, production animations and reusable outro remain gated on approval.


### Owner Preference: Separate Active and Historical Source Files (2026-12-08)

The original full-length edition's 11 source, storyboard, timing, pacing, outline, transition and visual-direction files are now in `videos/001_riemann_hypothesis/archive/Legacy_Edition/`; compact and documentary retain their separate edition folders. The shared research report, source register and recording-source audit are in `research/`. Their original bytes are preserved; the active documentary's canonical content, scene source and generated media are unchanged. Only README.md, video.yaml and theme.yaml remain as tracked loose files at the video-project root. Older validators remain usable through `pipeline.project.project_input` and `legacy_dir`, which also support old flat templates/fixtures, but do not fall back to stale loose files after a category is established. Use `python -m pipeline.validate_all 001` for active-edition checks by default; explicit older `--stage` commands and `--stage all` remain available for historical compatibility. `--stage documentary` checks the active narration/storyboard package without synthesis. Update path consumers and tests before moving any source; avoid duplicate root files. CI artifact extraction uses the relocated diagnostic preview directory. Existing local media, caches and user-created untracked files are not moved or deleted by this source-only migration. Earlier path references in historical logs and documentation may describe their former locations. This section supersedes earlier guidance to retain the original edition files loose at the video-project root.


### Unified Workspace and Single Archive (2026-12-08)

Owner requested one active production and one archive, a clean Explorer, and no needless workflow folders. The active script, storyboard, chapter JSON and editorial documents are now in `videos/001_riemann_hypothesis/documentary/`. The superseded original and compact editions are in `archive/Legacy_Edition/` and `archive/Compact_Edition/`; historical prototype previews belong in `archive/Experimental_Previews/`. This replaces the previous editions directory and the separate previews/Archive directory. The script and chapter JSON bytes are unchanged, as are existing audio and scene code. Shared research remains in research/. Active previews keep Chapter_XX/Vn and Production_Files layout. The renders/ folder is reserved for production-quality renders; diagnostic s00 and qaNN renders go to qa/generated/Scene_Renders, and diagnostic previews to qa/generated/Scene_Previews. Old generated categories are migrated with the existing `python -m pipeline.organize_previews 001` dry run, followed by `--apply` after stopping renderers. Only known categories move; collisions are rejected, report pointers updated, and the old archive container is removed only if empty. Local media, cached audio and unknown user files are not deleted or regenerated. Old logs can still refer to historical paths. The previous naming and numbering rules remain in force.

Keep root assets (shared music, fonts, branding), config (reusable settings), pipeline (CLI), shared (reusable code), templates (future projects), tests (regressions), docs (workflow), scripts (automatic terminal logging) and videos (projects). Do not merge unrelated Python packages or remove validation to tidy the GUI. Keep .venv, .cache and .tmp intact: the active interpreter, expensive reusable cache and terminal logging hook/backup are not disposable clutter. Pytest cache, bytecode and package metadata are generated, but deleting them gives little benefit; the tracked VS Code workspace settings hide these along with .venv, .cache and .tmp from Explorer and exclude bulky generated paths from search/watchers. No global user settings are changed. All folders remain available in the terminal. The old full and compact validators remain available but are not the active workflow. Active validation is `python -m pipeline.validate_all 001`; chapter batch rendering remains `python -m pipeline.review_documentary_batch 001`. Do not re-render solely for organizational changes.

The previous CI run at ebc6a56 had 143 passes and four failures: three schedule tests still read the old transition location and one preview test incorrectly expected an empty reserved version not to be classified as incomplete. This update corrects the path and simulates a completed run in that test. Full CI and local migration still need verification. This organizational policy supersedes earlier folder descriptions in historical notes.
