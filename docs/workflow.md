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

## Narrator audition and reusable outro

Run `python -m pipeline.audition_voices 001` to generate the identical audition passage for each candidate in config/voice_auditions.yaml. The command queries Edge TTS's live catalogue, uses the listed fallback when necessary, caches samples independently, and writes audio/auditions/playlist.m3u, MP3s, sample.txt and report.json. Open the playlist with VLC. Voice identity and pitch/rate settings are reported explicitly; unavailable voices are not silently substituted outside the declared fallback list. This does not change config/narration.yaml, production narration or timestamps. Select a permanent voice before realigning the storyboard. Check publishing usage rights before release.

Outro design requirement: the reusable outro must match actual permitted YouTube Studio end-screen placements (use its templates, snap grid and preview). Reserve the last 5–20 seconds for the overlay and unobstructed click regions; no baked-in thumbnails pretending to be clickable. Verify layout in Studio before committing fixed element positions. A video-specific bridge lands on the same universal branding anchor, followed by reusable outro animation and separately cached narration. The duration and fixed placement remain unapproved; do not extend the main timeline silently. Official reference: https://support.google.com/youtube/answer/6388789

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

## Content-dependent visual holds

The owner approves the baseline sentence gaps but wants pauses to follow the mathematics rather than a fixed cadence. A thought group may specify a `visual_hold` with a reason and sequential `phases` (action and planned seconds). The pause compiler chooses the greater of the approved baseline and the sum of those phase durations, then the audio builder subtracts estimated natural speech gaps before inserting silence. Concurrent actions should share a phase. Longer holds are flagged for playback review (default threshold 10s), not silently capped. The report includes the editorial budget and actual inserted silence. Current opening diagnostic budgets are estimates, not rendered animation durations. Production requires authoring scene-specific holds across all chapters, revising the visual budgets after playback and realigning affected timestamps. Voice pitch/rate and existing source audio stay unchanged.

## Editorial pass 3 and migration gate

Video 001 script.md is revised, with exact spoken thought-group coverage in pacing_plan.json. Run `python -m pipeline.validate_all 001 --stage pacing`. It validates text, segment order, legacy scene IDs, retained cue phrases, visual-hold structure and summary counts. Existing Ava audio and storyboard remain legacy. The manifest's narration_migration: pending blocks the old narration CLI and production rendering; diagnostic scenes remain available. Full paced narration generation, measured retiming and dated-claim recheck are still required. Do not silently drop old scene-end holds or count minimum gaps as net new silence. Shared outro is separate.

## Andrew narration and local retiming candidate

Read videos/001_riemann_hypothesis/recording_source_review.md. Run:

```sh
python -m pipeline.generate_paced_narration 001 --acknowledge-source-review
python -m pipeline.validate_all 001 --stage andrew
python -m pipeline.retime_paced_storyboard 001
```

The exact approved ShortName is resolved from the local audition, or use --voice with the exact heard voice. Generated audio and timestamp data live in audio/andrew/review-*/; latest.json is updated only after validation. The old Ava WAV and tracked storyboard are preserved. Reuse matching cached speech, add only required sample-count silence, independently reconstruct the PCM hash and check shifted word boundaries. Retiming creates a local alignment candidate, preserves scene IDs, anchors, cues and outgoing transition budgets, redistributes other old scene-end holds into the new pacing, and retains the concluding hold. It checks storyboard coverage and schedules at 30/60fps. Final duration is rounded up to a whole second for compatibility with the legacy integer-duration validator; no forced 44-minute target. This is a review candidate, not production activation. Listen to the audio, inspect the timing report, and review actual motion before promoting. Outro and music still separate. The Clay Dec 4 page was not directly accessible; acknowledge that limitation before synthesis and recheck before publication.

## Compact first-video edition

The owner has selected a 20–25 minute target. Use editions/compact/ as the next editorial candidate, not the long-edition audio. Run `python -m pipeline.validate_compact_edition 001`. Read the required on-screen information ledger and retain the original sources and math QA. Compact audio generation and retiming need separate support; no full-edition command should be used to generate compact output accidentally. The validated long Andrew bundle remains available. Final duration, readability and outro placement require review.

## Discovery-led compact editorial pass 5

Read the compact edition teaching_review.md as well as script.md, pacing_plan.json and information_ledger.md. A group's during_speech direction is distinct from its post-group visual hold. Preserve genuine prediction time, original recurring motifs, rigorous conditions and named anchor handoffs. Scene-specific music directions are proposals only. The validator checks structure, not audience comprehension. Measure new speech, author actual word cues and review real audiovisual prototypes before locking runtime.

## Compact Andrew audio generation

Run `python -m pipeline.generate_paced_narration 001 --edition compact --acknowledge-source-review`, followed by `python -m pipeline.validate_all 001 --stage compact-audio`. No dependencies added. Explicit edition identity, separate cache and locator under audio/andrew_compact/ prevent mixing the full and compact scripts. Matching prior cache entries are copied for reuse. The review report uses actual sample counts and words, preserves the legacy transition and ending reserves as provisional budgets, and includes the proposed outro in the runtime comparison. It is not the final storyboard or cue authoring. Read recording_source_review.md, and review the measured report before moving to the compact storyboard stage.

## Preferred music auditions

Run `python -m pipeline.audition_music 001` after compact-timing validation. Downloads the five owner-ranked Cylinders tracks to `.cache/music/cylinders`, checks media format and length and archive SHA-1 where known; records local SHA-256 and license. Builds matched voice-only and ducked music excerpts of s01 and s29 from the measured compact timeline. `--download-only` skips audio auditions. Listen to `audio/music_auditions/latest.m3u`. Music excerpts are provisional; do not infer emotion or approve final placements from filenames. Preserve license attribution and disclose edits in final credits. No additional dependencies. No audio committed.

## Universal outro preview

Use `python -m pipeline.preview_outro 001`, then `python -m pipeline.validate_all 001 --stage outro`. The shared candidate uses original mathematical geometry, fixed brand theme, separately cached approved voice and proposed Cylinder One. Output lives in `.cache/outro/review-*/`. The existing compact timing remains unchanged. Read `docs/outro_review.md`: use the actual YouTube Studio template/snap grid and preview before approving placement, keep the first-upload CTA accurate, and render the topic-specific bridge to the fixed anchor when the finale is implemented. No fake buttons or thumbnails. Pin the approved master after real playback review.

## Outro v2 placement calibration

The owner requires two videos and one channel-logo Subscribe element. The selected candidate places two stacked videos on the right and avatar on the left, leaving a small header above. Use the clean 18-second render for final assembly. Upload only the separate 30-second `03_studio_test_ONLY.mp4` as an unlisted test, set three real elements from 17s to the end and check the actual Studio snap grid and preview. `studio_layout_guide.svg` is a provisional reference, not a verified template or video layer. Preserve the existing outro entry anchor; the settled header changes to v2. Reuse unchanged cached speech; no main narration or timeline changes.

## First connected compact prototype

Run `python -m pipeline.preview_compact 001` to build s01/s02 from the validated compact bundle. Defaults to preview resolution and FPS, two independent render jobs bounded by configured workers; `--final` uses configured final profile but is still a review candidate. The legacy render manifest remains untouched. Validate math cache, measured schedule, exact clip frame counts, paired anchor state and decoded boundary frames; join only if those checks pass. Audio uses exact scene PCM plus sample padding and a single uninterrupted licensed music excerpt. No narration regeneration. Review actual video, source-linked content and PNGs before scaling. See the compact prototype manifest for scene sources.

## Live parallel render progress

The render monitor uses DNF-style fixed-position tqdm rows (one per active renderer), refreshed every second in interactive terminals; redirected output receives labelled updates every three seconds. Shows actual completed scene frames where available, separate current animation fraction, elapsed time, PID, log-idle status and observed Linux CPU tick activity. After 30 seconds with no observed frame/animation progress, it explicitly flags NO PROGRESS; this is advisory, not proof of deadlock. Untimed scenes show animation counts and elapsed time rather than invented total percentages. Rows are reused as workers finish; completed/failed jobs leave readable status lines. A silent heartbeat does not prove active computation. Renderer errors include the last diagnostic lines and retain complete per-scene logs. Connected previews stop remaining workers on a required render failure; Ctrl+C cancels the worker process groups. No timing or frame validation is relaxed.

Compact preview additionally captures Python stack snapshots in the scene render.log if one scheduled animation runs longer than 45 seconds. The snapshots are diagnostic, not automatic timeouts. If the monitor shows NO PROGRESS, inspect the log and process/session tree before interrupting; do not assume parent CPU is the full encoder workload.

## Typography and layout gate

All shared ordinary text and graph numbers use one resolved font family per render: preferred Consolas, otherwise explicit DejaVu Sans Mono (no automatic font download; the latter is commonly installed on Linux). Print selected family and fallback status before rendering; record in compact report and pin to all child renderers. Use shared math_label for standard AMS TeX equations. Actual source for the preferred ordinary-text default: https://github.com/3b1b/manim/blob/master/manimlib/default_config.yml ; separate TeX templates: https://github.com/3b1b/manim/blob/master/manimlib/tex_templates.yml. No claim all 3Blue1Brown scenes use this font. Use header_block for stacked text, reserved boxes for distinct regions, replace retired labels rather than accumulating. CompactPrototype.check_layout checks actual mobject bounding boxes and a minimum gap in normalized coordinates at explicitly registered settled states, excluding intentional mathematical intersections. A missing checkpoint report, collision or unsafe placement blocks the candidate. preview_compact extracts named sXX_layout_*.png frames in addition to generic samples and boundary frames; inspect the rendered images and full moving video, not just report PASS. The checks are not OCR or comprehensive per-frame collision detection. Typography changes invalidate old rendered previews (including the outro), not audio or timing.

For a stable future composition, construct the actual diagram and its labels together and preflight their bounds before rendering any frames. The Ulam field now uses a shared ulam_display factory with reserved bands and one common cell spacing for all morphs; its regression test checks actual Manim text and all 101×101 coordinate data. Keep the final settled checkpoint too, and report actual gap/bounds on failure. Never relax the collision gate just to obtain a video.

Opening reconstruction now preflights every actual counter/question and complete historical title composition using shared/components/reconstruction_layout.py. Arrange the title block before fitting, fit labelled axes before calculating plotted points, and preserve the separate legend band. Test complete scene compositions in CI, not isolated label pairs alone. Keep runtime checks of actual settled objects after transformations.

## Music and narration delivery review

Use `python -m pipeline.review_audio 001` (or `--music-only`) after compact alignment. Compares old mix with the new independent 125% pause amplitude, using original measured word timings and protected speech intervals. Short gaps do not pump, cosine ramps return to normal before speech. `config/pacing.yaml` remains the legacy identity-bearing config; current mix controls live in `config/music_mix.yaml` so adjusting music never invalidates synthesized narration. The review module preserves the existing source audio, exports two rephrased complete thought groups, and writes manual ElevenLabs audition text. If existing connected prototype hashes, plan and identity match, remux the same video with the revised music without rendering. Listen before selecting wording/provider; accepted regeneration requires updated measured word cues, revalidated timeline and playback. No audio files or credentials committed. See https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices and https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps for optional provider audition/alignment.

## Computer Modern typography (supersedes earlier Consolas guidance)

The exact user reference is the 2016 zeta scene at https://github.com/3b1b/videos/blob/master/_2016/zeta.py: WhyPeopleMayKnowIt uses OldTexText. Use `shared.components.typography` for explicit Computer Modern Roman TeX text and matching math. `label` escapes literal prose; `math_label` accepts mathematical LaTeX. No Pango system-font substitution. Existing LaTeX/dvisvgm prerequisites suffice. Cache generated SVGs and construct counters and tiles before timed animation; never compile TeX per frame. Preflight actual label bounds and inspect decoded preview frames after the change. Previous font policy and rendered previews are superseded; narration and timing stay valid.

## Motion quality gate

Owner requires continuous purposeful object morphs; use a clean smooth crossfade when direct transformation is unavailable or misleading. Do not add a visible new mobject in the middle of a shot without animation, duplicate original geometry under a moving object, or let fixed stroke widths dominate tiny scaled shapes. Register each significant transition using `CompactPrototype.review_motion(clock,name,start_frame)` immediately after its scheduled window. `preview_compact` now extracts exact decoded frames before, during and after each window into named `sXX_motion_*.png` contact sheets, with full-resolution samples in their folders. These are review aids; full-speed audiovisual playback remains mandatory. Preserve measured timing and canonical anchor identity. No claim of smoothness from matching endpoint pixels alone.


## Narration delivery revision 1 (2026-12-07)

Owner requested a full-track review of awkward intra-sentence gaps before regenerating. Archived compact Andrew metadata covered all 85 groups, 2,920 provider words and 2,835 within-group intervals; 29 exceeded 400 ms, including normal sentence pauses. Targeted wording edits focus on lists, abbreviated counts and formula phrasing, without altering the voice, speech rate, planned holds, scene IDs or semantic cue phrases. Provider timings are estimates; actual acoustic naturalness has not been verified. New audio and timing must be generated and rechecked locally; keep previous bundles. No paid provider switch or automatic speech editing. See editions/compact/delivery_review.md in video 001. Dated proof and prize claims remain inherited and require separate verification.


## Repository-local storage (owner requirement, 2026-12-07)

Keep every project-specific output, including temporary exports, upload ZIPs, reports, media and scratch work, inside the math-videos repository checkout. Never direct project outputs to ~/Downloads, ~/Desktop or other external user folders. Use the existing ignored audio/, previews/, renders/, .cache/ and qa/generated/ locations for their intended purposes; use root .tmp/ for disposable archives and scratch files. Create it with mkdir -p .tmp when necessary. The root /.tmp/ is Git-ignored; never commit its contents. Do not move or delete existing user files without permission.


## Terminal logging (owner requirement, 2026-12-07)

The owner routinely captures terminal output to a temporary text file for copying into ChatGPT. Supply consolidated commands with logging already included; never require manually appending redirection. Use `bash scripts/run_logged.sh --copy COMMAND [ARG ...]` from the repository root after activating the environment (or absolute script path from elsewhere). For chains use `bash scripts/run_logged.sh --copy bash -c 'command1 && command2'`. The helper changes to the repository root, creates ignored `.tmp/`, overwrites `.tmp/temp.txt` with combined stdout/stderr via tee while keeping live progress, and preserves command or log-write failure status. Optional `--copy` uses an existing Wayland wl-copy or X11 xclip when available; otherwise the log remains accessible, with no install or system changes. Do not start simultaneous logged runs because the log has one fixed path. Use plain commands only where interactive terminal behavior is necessary. For first pull before the helper exists, include `git pull --ff-only origin main` first, then invoke the helper. No Downloads output.


### Clean terminal logs

Owner does not want internal Bash debug traces (`+ statuses=...`, `+ printf ...`, etc.) in normal terminal output or copied logs. The logging wrapper disables inherited/explicit xtrace at entry; retain actual stdout, stderr, progress, legitimate plus-sign text, failure codes and final log/clipboard status. Do not remove lines by filtering on a leading plus sign. Do not invoke child commands with debug tracing unless explicitly requested.


### Automatic logging in the Bash virtual environment (owner requirement, 2026-12-07)

Owner wants normal pipeline commands without manually calling the logging wrapper. One-time opt-in: from repository root run `bash scripts/install_auto_log.sh`, then `source .venv/bin/activate`. Installer appends an idempotent, repository-local hook to the ignored .venv/bin/activate, with original backup in .tmp/activate.before-auto-log. The sourced hook intercepts only `python -m pipeline.*` and `python -m pytest` in the matching active Bash venv, using the existing run_logged helper, unbuffered Python output, and automatic clipboard copying. Other Python commands, interactive Python, Git and other shell commands remain unchanged; after deactivation the function is dormant. Does not edit shell startup files or export the function to child processes. If an unrelated python alias/function exists, it skips installing the shell function. Each invocation replaces .tmp/temp.txt; do not run simultaneous logged commands. Use `command python ...` or `MATH_VIDEOS_AUTO_LOG=0 python ...` to bypass logging for a command, and explicitly use run_logged for a combined multi-command log if needed. Reinstall after recreating .venv; ordinary activation thereafter enables logging. No global terminal redirection. Provide plain python pipeline commands by default after installation.


## Approved opening audio and s03 candidate (2026-12-07)

Owner explicitly approved narration revision 2, music mix and synchronisation after review-4w2gkov0 (music-only remux of the measured compact opening). Retain Andrew -8% rate, -5Hz pitch, existing validated review-3seslwmn, and independent music_mix.yaml revision 2 with 125% meaningful-pause gain. No new TTS, timing edits or global soundtrack placement approval. s03 now builds two exact trees 60=4×15=6×10, reuses seed tiles 2,3,5, shows separate duplicate 2, completes trees in 2s, aligns their leaves in 1s, observes 1s, and names unique prime factorisation up to order as a theorem (example not proof). Shared exit factor_leaf_row retains 2,2,3,5 and product, for s04 to distinguish multiset from distinct primes. Connected preview extends s01–s03, verifies both adjacent anchor states and decoded boundary pixels, and mixes one continuous Cylinder One excerpt. Review actual full-speed motion and checkpoint frames before approval. CI and local render remain separate gates; no new local visual results claimed. Use normal `python -m pipeline.preview_compact 001` with installed automatic Bash venv logging. Source review/outro and later scene soundtrack choices remain outstanding.


## Connected production batch s04–s13 (2026-12-07)

Owner explicitly approved the rendered s03 and requested at least five additional minutes per review instead of one scene at a time. Use larger coherent chapter batches. Previous measured compact review placed s03 end at ~120.5s and s13 end at ~472.7s: approximately 352s additional (5:52), current precise duration comes from the owner's validated revision 2 frame grid at render time. Implemented s04–s13 as a connected candidate: finite hypothetical prime list and Euclid, factorial composite gaps, exact small pi staircases and sampled large-scale count, density and integral from 2, signed residual, geometric and harmonic sums, Basel/zeta, geometric rows, unique exponent choices and Euler product/domain. The approved audio is unchanged; no TTS or timing modification. Reuse shared canonical mathematical anchors and existing Computer Modern typography, preserve all measured cues/holds. New crossfaded licensed music placements use Cylinder One, Two, then Five as needed, with the approved opening speech/music RMS reference and 125% pause policy; later track placements and complete mix still require listening. No automatic looping, and the final clip can fade at its own end. `python -m pipeline.preview_compact 001` renders s01–s13 with up to 8 workers and verifies all 12 decoded boundaries, registered layout/motion checkpoints, and exact PCM/frame grid. `--through s03` or another implemented endpoint limits prefix review. Do not equate static layout tests or CI with actual rendered approval. Dated proof source review and outro still pending.


## Documentary reset (owner decision, 2026-12-07; supersedes compact runtime goal)

The owner reviewed the rendered opening/chapter batch and found serious visual issues, but more importantly judged the compact narration jarring, compressed, unintuitive and too technical from the outset. Do not repair or extend the compact renders as the active production path. Keep both previous scripts, approved technical audio/music settings, numerical cache, and implemented scenes as reference assets; prior audiovisual approval does not mean editorial approval of the current film. The new preferred editorial edition is `videos/001_riemann_hypothesis/editions/documentary/`. Owner explicitly accepts 40–45 minutes or a longer runtime if coherence requires it; no hard length cap. The target is an original polished pop-science documentary for a curious general audience, with high-quality intuitive mathematical storytelling inspired by the teaching principles of 3Blue1Brown, not imitation of his exact dialogue, assets, brand, voice, or choreography.

Write the narrative first: hook with a genuine observable mystery, then one motivated question at a time; ordinary examples before symbols; explain the connections between consecutive ideas instead of compressing them into declarations; demonstrate a simpler case before returning to the general result; reserve formal derivations for an optional technical appendix when not needed to understand the plot. Introduce jargon only when its visual meaning is established. Use continuous spoken thought groups, natural sentence lengths, bridges, repetition with a purpose, anticipation, and brief recaps. Let the audience see what the narrator is referring to; show a concrete example (e.g. s=2 recovers Basel) before moving to general expressions. Keep narration pace unchanged unless audition evidence warrants a change. Do not turn each sentence into its own shot or slide, and do not rely on arbitrary silent gaps to fix missing explanation. Pause for genuine observation, prediction, or aesthetic appreciation after the relevant spoken thought is complete. Design a detailed shot-by-shot animation plan from the approved script, with exact cue phrases, numerical examples, persistent object identities, transition intent, and time for understanding. Keep full-speed visual review, computed data, layout, anchor, motion and timing validation. Review at meaningful chapter-sized batches after the editorial gate, rather than one scene at a time. No further full synthesis or rendering until the new script and detailed plan are approved; do not overwrite old audio or retime using old timestamps.

### Documentary editorial workflow
1. Read `editions/documentary/README.md`, `reference_analysis.md`, `script.md`, `storyboard.md` and `source_review.md` before production. Canonical chapters/ch01.json through ch06.json store prose, exact cues, hold-end phrases, proposed duration and semantic entry/exit. Markdown files are reading copies. Use the independent editorial validator `python -m pipeline.validate_documentary 001`.
2. Review and approve writing and planned demonstrations, including the opening hook, Basel bridge, finite Euler expansion, complex input/output, explicit-formula climax. Audit unnecessary technical detours. Do not synthesize the full documentary until approved. Build a separate edition-specific audio and alignment pipeline after approval; fresh measured timestamps only.
3. Produce an opening/bridge prototype and verify actual motion, clarity and listening experience before chapter-sized production. Keep previous compact renders and diagnostics intact. Automatic virtual environment logging still applies; no external Downloads output.


### Isolated documentary listening audition

After the owner's successful editorial validator output, prepare only d01, d07 and the connected d09–d10 bridge with `python -m pipeline.audition_documentary 001`. Uses the approved Andrew settings and an independent ignored `audio/documentary_auditions/` cache, preserves the exact canonical spoken text, splits only at authored sentence-end observation holds or beat boundaries, and produces natural (no added silence) and planned-pause versions from identical provider PCM. Listen to natural first; planned silent holds are placeholders for missing visual demonstrations. This is not full script approval, music scoring, animatic or measured production alignment. No previous audio is overwritten; do not generate full documentary narration until the owner approves the narrative and sample listening. Existing automatic logging applies.


### Documentary pause revision 2 (owner feedback)

Owner found the new audition too fast-paced and explicitly wants short pauses for viewers to grasp concepts. The articulation setting remains approved Andrew at -8%, pitch -5 Hz, volume +0%; previous natural audition deliberately inserted no silence and full planned version only had selected visual holds. Use short minimum word-boundary gaps at complete paragraph endings (1.10s), questions at paragraph endings (1.50s), selected key concept endings (1.40s), and beat boundaries (1.60s). Explicit storyboard demonstration holds take precedence and must not be added twice. The balanced listening variant uses a maximum 2.50s *target* for authored visual holds; actual natural pauses are never shortened. The planned variant preserves full visual budgets. All three new variants use identical newly segmented speech PCM; prior audition grouping was different, so provider prosody may differ even at the same rate. Do not insert pauses mid-phrase or mechanically after every sentence. Prefer balanced playlist for listening; adjust actual animation holds with render/playback. No changes to canonical wording, previous edition settings, earlier audio or production timings. Generate only the four sample beats; no full narration until approved. Command: `python -m pipeline.audition_documentary 001`.


### Owner-approved documentary pacing direction and audiovisual pilots (2026-12-07)

Owner listened to revision 2's balanced and planned samples and found both good. Balanced sounded more natural for listening alone; longer planned pauses are acceptable when meaningful visual demonstrations accompany them. Retain the approved Andrew voice, articulation rate -8%, pitch -5Hz, volume +0%, and exact narration. Use the short balanced thought/question/concept gap policy throughout; retain full planned visual budgets only where the animation earns them, reassessing actual motion and hold lengths at playback. Do not equate this sample-level approval with approval of the entire 5,902-word script or final audiovisual quality. No new TTS for the next gate. `python -m pipeline.preview_documentary 001` reads the latest revision-2 audition and checks its script/chapter/policy identity, report and planned WAV checksums and sample counts. It generates two separate previews (opening d01, Euler bridge d09–d10), never concatenates these nonadjacent passages into one story, and uses an independent documentary cue schedule based on actual provider word onsets and decoded PCM. The first uses calculated conjugate-pair waves and independently computed exact staircase; the second introduces integer choices, two-bracket expansion, reciprocal-power terms, geometric cancellation and the final identity. The existing music policy is retained for review using cached licensed tracks, but new placements are provisional. Output under ignored `previews/documentary_prototypes/review-*`, with voice-only and music MP4s, review.m3u, timing/layout checkpoints, decoded motion contact sheets, and report. This is a new candidate, not an already rendered or approved film. Manim/actual audio and subjective motion must be verified on the owner's Fedora machine; current local environment lacks Manim. Stop and fix failed cues, overlap or abrupt motion before full narration or further batches. `--samples opening` or `--samples euler` isolates a pilot only if needed. No old files deleted.


### Approved storytelling pilots; first connected documentary chapter (2026-12-07)

Owner reported successful local opening/Euler audiovisual render in `previews/documentary_prototypes/review-v4koc1dx` (Euler 6,387 frames at 30fps; cached Cylinder One/Two), then explicitly responded positively after full-speed review. Treat both pilots as the owner-approved reference for documentary narration, intuitive visual development, and meaningful holds. No assistant claim of independently viewing local MP4s. Continue in coherent chapter-sized batches of at least five additional minutes where practical; first Chapter 1 (d01–d05, 1,203 canonical words, 965 additional words after the approved d01). New script is unchanged. `python -m pipeline.preview_documentary_chapter 001` generates only d02–d05 using approved Andrew settings and short paragraph/concept gaps plus planned demonstration holds, copies approved d01 planned WAV byte-for-byte, compiles fresh local measured cue schedules, renders five connected beats, checks four canonical boundary states and decoded boundary pixels, and mixes one continuous licensed music bed. Opening choreography retained; its final settled integer-strip composition is now a shared anchor. New motion/layout/frame checkpoints and cue scheduling tests are included. Audio bundles live in ignored `audio/documentary_ch01/`; output in `previews/documentary_ch01/`. To retry a render without synthesis use `python -m pipeline.preview_documentary_chapter 001 --reuse-audio`; `--audio-only` prepares just Chapter 1. No full-film narration, no changes to compact edition or approved audition files. New chapter score, actual new animation quality, and exact measured runtime remain subject to owner playback; static checks do not prove smoothness. The approved Euler bridge remains available for Chapter 2.


### Pre-render editorial and animation audit (owner request, 2026-12-07)

Before generating any new narration, owner requested that the assistant review its own material and improve it. Audit of the actual Chapter 1 code and canonical script retained the approved opening and Euler bridge, exact script, voice/pause policy, numerical data and the first connected chapter scope. Improvements: the second multiplication example uses a copy of the actual prime 3 rather than deforming 2 into 3; both factor trees are expanded before the comparison question; Euclid's list is introduced at the hypothetical assumption, and composite offsets appear before their computed values; the prime counter now visibly draws a horizontal segment while moving, then creates a vertical jump and increments only upon reaching a prime; the million-range plot has a separate exact-step inset; density rectangles refine on one real coordinate system, and integral notation is delayed until the explanation; the signed prime-count gap gets a labelled magnified ruler with actual values before transferring differences to zero, then the actual residual trace emerges and its vertical scale expands. Two-action windows reserve frames for both actions rather than accidentally consuming the entire cue interval. The review found no need for a narration rewrite. Added an offline no-TTS/no-music `python -m pipeline.preflight_documentary_chapter 001 --workers 2 --resolution 270` command, now a CI step: five actual synthetic-timed renders, settled layout frames, ten selected moving-window contact sheets and four decoded boundaries. Synthetic schedules never promote to production or replace the approved measured audio. Actual output and subjective animation quality remain unverified until the preflight executes and the real narration/render is reviewed. Do not claim to have watched local videos. Future chapters should be audited before generation, not simply implemented and handed off. The normal Chapter 1 command is unchanged; retry with `--reuse-audio` only after a valid Chapter 1 audio bundle exists.


### Owner's permanent documentary visual direction (Chapter 1 review, 2026-12-07)

The first narrated chapter review is not production-approved. Owner provided eight screenshots and specific feedback; preserve these requirements for all chapters and future videos unless explicitly superseded. (1) Parallel headings must use matching visible font sizes, visual hierarchy and vertical alignment; plot areas in the same comparison must share top/bottom alignment, axes positions and units appropriate to the demonstration. Do not treat successful layout bounds as adequate design QA. Use the Computer Modern style already approved. (2) When showing an approximation, progressively add actual mathematical terms, with a readable count and a settled comparison; do not imply pointwise monotonic convergence. Mark the relevant x-coordinate on the axis itself and keep the guide and marker through transformations. Opening should build through 1,3,6,10,20,35,50 computed wave contributions and keep x=13 labelled. (3) Preserve object identity, order and provenance in factor trees: no unexplained sorting or substitution. In the 60 example retain 2,2,3,5 versus 2,3,2,5 and explicitly emphasize matching 2s, 3s and 5s, not just the repeated 2s. If reordering is ever needed, animate and explain the permutation visibly. (4) Teach with unambiguous representations; avoid unexplained dots, bars, boxes or symbols. Replace Euclid's triple-dot illustration with an actual number line showing multiples of three, 30 and the single step to 31, with the remainder explicitly labelled. (5) Use continuous numerical viewport changes rather than crossfades between plots of the same function, particularly pi(10), pi(100), pi(1,000), and pi(1,000,000). Zoom into the SAME prime-count staircase near 500,000, with exact prime steps and absolute counts, then zoom back out. No arbitrary inset near zero; do not fabricate local fluctuations from interpolation. (6) Animate density rows progressively with exact counts; ensure at least three seconds of completed comparison, not rapid entrance/exit. Bars should align with values and have readable labels. (7) Show integral approximations with successive visible refinement, e.g. 4→8→16→32 actual left-endpoint rectangles, on fixed axes; allow time to see the splitting and final approximation. (8) At the beginning of each documentary, allow 2–3 seconds without narration or graphics (soft score may begin); no separate branded intro needed. Use a reusable understated chapter-number and title card at each chapter start. Current Chapter 1 implementation places 2.5 seconds of empty canvas then a 3.5-second chapter card before narration. For subsequent chapters use the corresponding chapter title and ensure cards are part of the measured timeline, not overlaying speech. (9) Maintain balanced ordinary speech and longer justified visual holds. Extend safe complete thought boundaries using inserted silence, not faster narration, dialogue deletion or a generic forced pause after every sentence. (10) Always self-audit both static frames AND moving sequences at useful playback speed, including semantic correctness, object persistence, matched typography, axis alignment, legibility, actual reveal timing, and observation windows. Technical PASS (frame counts, anchors, layout bounds) is a gate, not evidence of editorial quality. Treat owner playback comments as binding acceptance criteria; review the revised chapter before continuing to the next chapter. No claims of independent local playback unless files are actually available.

Chapter 1 revision 2 implements these requests; unchanged canonical narration and underlying PCM. Additional silence is inserted into a derived WAV at existing validated group starts, plus the 6s opening lead. Original chapter and approved audition audio stay byte-for-byte unchanged. Added 4s for opening waves, 2s for factor comparison, 3s for remainder, and 4+3+3s for million-range zoom, density and integral observations (25s total added including opening lead: 6+4+2+3+4+3+3). The measured schedule and word metadata are shifted accordingly; synthetic preflight uses same edit rules. Regenerate no TTS: `python -m pipeline.preview_documentary_chapter 001 --reuse-audio` after a revised preflight passes. If no valid existing audio bundle exists, generate only the chapter using normal command. Final subjective quality and real narration cue budgets remain unverified until rerender and playback. Do not start Chapter 2 before approval.


### Owner refinement: graph geometry and residual clarity (2026-12-07)

Owner identified detached gold points during the first prime-count staircase zoom and requested that both axis scales move with the graph. Every moving mathematical chart must use one numerical viewport transform for the data curve, highlighted points, axes, ticks and labels; never independently fade or morph a marker while rescaling the curve, and never display stale tick values. The prime-count sequence now computes the actual visible interval and counts at each animation frame; axis marks move and update in current numerical units, exact small-window steps and selected prime markers use the same affine projection, and markers fade only while attached. Larger intervals are explicitly sampled. Preserve the same plot rectangle and no full-chart crossfade. For residual demonstrations, choose the final data-derived readable axis range from the beginning (for the existing dataset, −148 to +148); avoid unnecessary −296 to +296 scale and subsequent magnification. Distinguish auxiliary measurement guides from the mathematical curve using a different color and line style: gold dashed, thin, subdued guides versus solid purple residual, then fade guides and hold the unchanged trace. Never let a guide resemble a genuine spike or zero crossing. Owner requested these final Chapter 1 corrections before progressing; source edits and added regression tests do not imply successful new rendering or playback. No additional narration or silence edits. Use `--reuse-audio` for the next narrated render. Recheck the offline/actual rendered chapter and obtain playback acceptance before moving to Chapter 2.


### Chapter 1 approved; Chapter 2 production candidate (2026-12-07)

Owner explicitly approved the final Chapter 1 corrections and requested Chapter 2. Preserve Chapter 1 and all approved prior audio. Chapter 2 comprises d06–d10, 1,224 canonical words: geometric half-step demonstration, harmonic lower-bound blocks, Basel and parameter substitution, real convergence domain, and the approved Euler-product discovery. Reuse original d07 and d09–d10 planned audition PCM with checksum verification; synthesize only d06 and d08. A separate derived PCM timeline adds 4s for the chapter card/transition and 8s of additional complete-thought visual holds, without changing speech. Four render units (d06,d07,d08,euler) use shared canonical anchors, exact frame clocks, raw/decoded boundary checks and lossless YUV420 compression. The chapter starts with the previous integer-ruler anchor, fades into the Chapter 2 card and ends on the Euler product for the next chapter. No new opening blank screen for later chapters. Use `python -m pipeline.preflight_documentary_chapter 001 --chapter 2` before synthesis, then `python -m pipeline.preview_documentary_chapter 001 --chapter 2`; use `--reuse-audio` on retry. Chapter 1 remains the default and its approved preview is not overwritten. New chapter preflight is also a CI step. The chapter-specific music arrangement and actual local playback are pending review. Cross-chapter decoded boundary is not yet validated across independently produced chapter bundles; canonical entry is reused. Do not equate implementation and static verification with successful local render or subjective quality.


### Chapter 2 approved apart from the wall marker (2026-12-07)

Owner approved the Chapter 2 audiovisual review except for the bright white-looking rectangle at the end of the geometric half-step demonstration, and explicitly requested progressing to Chapter 3. Replace that filled rectangle with a subdued thin endpoint line labelled Wall, leaving the 1 m label visible. This retains the narrated wall as a destination, not an unexplained decorative shape. For future illustrations label unfamiliar semantic objects and avoid heavy bright shapes that obscure data or axis labels. No narration, other Chapter 2 choreography, or pacing changes. The corrected D06 appearance still requires rendered verification; preserve the approved source audio and use --reuse-audio for a revised Chapter 2 export. Proceed with Chapter 3 independently rather than reopening the approved narrative.


### Chapter 3 production candidate (owner approved Chapter 2 except wall marker, 2026-12-07)

Chapter 3: A function that leaves the number line, d11–d15. All canonical narration remains unchanged. Five connected scenes introduce complex coordinates and rotations (including exact angle addition), complex exponents through two fixed-length rotating arrows, a 32-term path with the true zeta output ring and 1/32 tail bound, actual square-map and zeta-map grids, geometric-series rational extension without claiming ordinary divergent sums equal their continuation, local angle preservation away from a vanishing derivative, and the first three numerical zero pairs and the universal RH statement. Ordinary complex plane panels use equal real and imaginary unit lengths, and the vertically compressed critical-strip overview is explicitly labelled as having different axis scales. Keep input/output marker geometry attached to the same numerical projection; exclude a pole neighborhood and split clipped paths rather than bridging discontinuities. Actual zeros come from the validated dataset, and the final wave is the actual first conjugate-pair contribution. Hypothetical off-line locations are clearly identified as hypothetical, not observed zeros. The chapter begins on Chapter 2's Euler-product anchor and includes the same 4s chapter-card lead as Chapter 2. Existing Chapters 1/2 narration and renders remain untouched; new narration required only for d11–d15. The corrected Chapter 2 wall marker is already committed and must be included in the eventual final export; no need to reopen the rest of that chapter. Run `python -m pipeline.preflight_documentary_chapter 001 --chapter 3` then, only after it passes, `python -m pipeline.preview_documentary_chapter 001 --chapter 3`; use `--reuse-audio` on retry. CI adds a separate Chapter 3 preflight and unit tests of numerical geometry, cue schedules, pole exclusion, tail bound and actual anchor constructors. Source and math review is not rendered/playback approval. Chapter 3 visuals, actual measured cue budgets, score, and decoded cross-chapter boundaries are still pending verification; do not claim independent local playback.


### Owner's Euler-product revision and permanent algebra-animation rules (2026-12-07)

Owner reopened only the D09–D10 Euler bridge after reviewing Chapter 2 and requested completing Chapter 2 before progressing. Do not treat earlier approval as final for these sequences. For all future mathematical videos: preserve each selected symbol's identity and source position; copy individual terms into explicit operand slots, introduce operators deliberately, and reveal computed results only after their operands arrive. Never morph a group of terms into a whole equation when that hides the operation. Explicitly show where every example comes from, rather than a random number list. Use ellipses for genuinely infinite rows/products/sums; if an illustrative matrix truncates them, label it as a finite window, never imply the finite result equals the full infinite expression. Animate distributive multiplication by showing selected operands, their actual product, and the result entering its destination; then show the extension to all prime factors, including units from unused primes. Explain negative exponents as reciprocals (p^{-s}=1/p^s). Derive geometric cancellation and visually connect each original infinite prime row to its own simplified factor before collecting the product. Review moving sequences, not only settled formulas, and keep enough time for a viewer to read each derivation. Do not ask the audience to perform unstated calculations.

Chapter 2 selects the separate `DocumentaryEulerRevised` class in `euler_revision.py`; the original isolated audition class and Chapter 3 are unchanged. Existing narration words, canonical script and source PCM remain unchanged; four safe complete-thought insertions add 14 seconds to the derived Euler timeline (2s after D09, 4s after the finite-distribution paragraph, 4s after the all-prime expansion paragraph, 4s after contraction sentence). Reuse original validated Chapter 2 audio. Existing Chapter 2 D06 wall-marker correction remains included. Preflight now captures the additional selection, examples, full-prime expansion and geometric contraction motion checkpoints. Added regression checks for selection products and hold budgets. Source changes are not rendered/playback approval. Run `python -m pipeline.preflight_documentary_chapter 001 --chapter 2` and, only on PASS, `python -m pipeline.preview_documentary_chapter 001 --chapter 2 --reuse-audio`. Review revised Chapter 2 before continuing. Chapter 3 in progress is not changed by this revision.


### Owner pacing correction: short pauses and natural equation spacing (2026-12-07)

This supersedes earlier long observation-hold instructions and the extra 14s Euler revision. The owner explicitly requested no pause longer than two to three seconds after reviewing Chapter 2. Target <=2.5s for deliberate observation/prediction gaps, with a hard 3s upper bound on estimated inter-group gaps; use narration time for extended animations instead of padding silence. Do not accumulate multiple hold policies. Leave approved Chapter 1 artifacts/source audio unchanged; apply the cap to Chapter 2 and later connected chapters. Chapter cards for later chapters have a 2s total lead; short inter-scene tail padding is limited to a target of 0.8s. Do not stretch, regenerate, or discard provider speech. Derive a separate capped PCM timeline by removing only identified, verified zero-padding samples, retime word metadata, retain original source and fail on nonzero proposed cuts or long provider-native boundary gaps. Provider word timestamps remain estimates; full-speed listening and cross-scene gaps require review. The previous long visual holds in the canonical editorial script remain historical source timing; the connected revision policy takes precedence. Do not change audition identity or request new TTS to shorten pauses.

Visual feedback: label both sides of the real convergence boundary (Series diverges / Series converges), keep the boundary tick at 1 legible, and arrange arithmetic using actual neighboring glyph bounds rather than equally spaced slot centers. No isolated gaps before equality signs or after plus signs. Keep the final explicit integer sum and simplified prime-factor product simultaneously visible and transform both into compact sigma/product notation, with the shared equality maintained. Contract prime rows during spoken explanation rather than in a long silent observation hold. Include final Euler reveal in motion QA. Chapter 3 authored scene choreography is unchanged, but its derived timing now uses the same shorter gap policy and must be retested. Re-run Chapter 2 preflight then preview with --reuse-audio; owner review remains the approval gate. Chapter 1 old hold behavior is intentionally not reopened. No rendered or listening approval is claimed.
