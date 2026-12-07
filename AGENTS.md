# Production instructions for agents

## Objective
Create clear, intuitive, original mathematics videos efficiently. Use Manim Community, Python and reusable components. Do not copy another creator's exact branding.

## Persistent preferences and handoff
- Read PROJECT_PREFERENCES.md and docs/PROJECT_HANDOFF.md at the start of a new session. Keep the owner's approved preferences current in version control; distinguish confirmed choices from proposals. CLAUDE.md uses the same brief. Do not begin timed production scenes using the old Ava alignment while the Andrew pacing review is pending.

## Mandatory rules
- Read the project's video.yaml, research, sources, script and storyboard before editing.
- Verify every mathematical assertion and numerical visualization against reliable sources or reproducible calculations. Record claim-level source references. Distinguish theorem, conjecture, numerical evidence and illustration.
- Keep mathematical calculations independent of animation code. Use shared components and central theme; generalize only proven reusable patterns.
- Each scene has a stable ID, one independently renderable scene class and a corresponding storyboard entry. Keep narration, visual beats and timing explicit.
- Use cumulative absolute frame rounding and ScheduledMathScene for aligned production scenes. Bind actual word cues by stable segment/index IDs, reject overruns and missed required cues, and validate encoded frame counts. Disable Manim partial caching for timed scenes until a cache can preserve verified frame counts. Narration stays separate until synchronized preview or assembly.
- Keep approved speech rate unchanged when the owner requests longer pauses; adjust silence between thoughts instead of slowing speech. Treat narration pauses as editorial thought-group decisions: preserve speech, count existing natural word gaps before adding silence, and recalculate word/sample alignment after insertions. Use the approved short gap defaults as floors, not fixed delays. For each meaningful silent demonstration, author a visual-action and observation budget, allow longer pauses when justified, and verify duration against actual playback. Never enforce a uniform pause length or fill time with idle frames; review long holds without silently capping them. Prefer music that supports the explanation without masking speech. Keep voice auditions and pacing prototypes separate from production audio. Record rights/source for music and verify before release.
- Do not invent audio timestamps. Use actual alignment after narration is generated; provisional durations must be marked estimates.
- Prefer discovery-led visual teaching: motivate with a question, show a concrete example and let viewers predict, reveal the mathematical relationship through continuous transformations, then introduce notation and rigorous conditions. Preserve recurring mathematical objects and matching scene-boundary compositions. Use original branding; treat other creators as teaching references, not templates to copy.
- For aligned videos, design meaningful object-to-object transitions at scene boundaries with shared deterministic anchor compositions and explicit motion windows. Render adjacent scene pairs, check last/first frames and review motion in playback. Never claim rendered continuity from a planning validator alone. Avoid gratuitous effects; semantic match cuts must not imply false mathematical equivalence.
- For settled scene boundaries, construct both sides with the same fresh Anchor factory, semantic IDs, camera pose and theme. Use explicit mapping for split/merge/fade, record actual anchor state, and validate decoded boundary frames using pipeline.validate_transition. Never use another worker's live scene state or rely on matching filenames alone.
- Design reusable outro visuals around the actual YouTube Studio end-screen editor: verify the current permitted element positions/sizes with its templates or snap grid, reserve unobstructed regions, and preview the real overlay before approving the layout. Never assume arbitrary coordinates or bake clickable elements into the video. Reuse an approved fixed composition and a video-specific seamless bridge; keep outro narration cached separately from main narration.
- Before full scene production, prototype and review the hardest visual, an explanation of a core mathematical operation, and a discovery/prediction scene. Save choreography and checks in the repository.
- Use config/rendering.yaml as the only pipeline pixel-resolution/fps source; default final UHD 2160p60. Keep a fixed 16:9 logical canvas, use normalized or scene-unit positions, and do not hardcode output pixel dimensions or frame counts in scene code. Separate caches/output by profile; verify actual encoded width, height and fps before assembly.
- Require exact constant-frame-rate packet timing; do not hide genuine frame loss or drift with a relaxed average-fps tolerance. The pipeline may losslessly remux tiny, unambiguous container rounding errors only after verifying contiguous frame indices and identical encoded packet payloads. Audio is assembled separately.
- Run scene batches with the configurable worker count (default eight independent Manim processes); each scene/profile owns its media/TeX cache and output lock. Do not have workers mutate shared source data or theme configuration. Keep batch logs and reports local; precompute reusable mathematical data safely before parallel rendering. Reduce workers if hardware resources are insufficient.
- Use semantic theme roles, shared typography, and normalized placements; preserve project theme overrides across every subprocess. Do not hardcode pixels or unrelated colors.
- Use readable labels, safe margins, clear axes and purposeful motion. Avoid overlap, clipping, overcrowding and unnecessary camera movement.
- Preview changed scenes at low resolution, inspect representative frames and transitions, then record visual QA. Do not claim inspection or rendering that did not occur.
- Precompute numerical plot data before parallel production. Use versioned, checksummed, read-only data bundles with explicit mathematical conventions and independent checks. No expensive zeta evaluations inside per-frame updaters; never invent numerical curves to improve appearance.
- Test computations, compare boundary cases and validate manifests. Never silently change mathematical meaning for aesthetic reasons.
- Regenerate only affected outputs once caching is implemented; preserve unrelated files and scene IDs.
- Never commit secrets, raw/generated narration, media renders, temporary files or unlicensed assets. Use .env.example for variable names only.
- Update docs and tests when changing shared APIs. Keep every video independently reproducible.
- Persist every repeatable validation as a runnable Python module or regression test; do not require users to paste ad hoc Python heredocs. Use pipeline.validate_all for local stage reports. Keep generated reports local.
- Report actual tests, renders, limitations and decisions. Do not mark unfinished stages complete.

## Project lifecycle
research -> script -> storyboard -> narration -> alignment -> animation -> QA -> assembly -> publishing. Approval of infrastructure does not imply approval of final video content.
