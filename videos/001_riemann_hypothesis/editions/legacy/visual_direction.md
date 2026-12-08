# Visual direction and choreography | Video 001

Status: revision 3, draft for review. Original channel identity; no imitation of another creator's exact designs, voice, characters or assets.

## Teaching method

Study [3Blue1Brown's zeta lesson](https://www.3blue1brown.com/lessons/zeta/), [Essence of Calculus](https://www.3blue1brown.com/lessons/essence-of-calculus/) and [Grant Sanderson's guidance on visual mathematics](https://www.3blue1brown.com/about/) as pedagogical references, not source footage. Prioritize a question, concrete mathematical object, a manipulable example, a reveal, then formal notation and conditions. When narration already states the formula, reveal its components on the spoken cues rather than changing spoken content. Historical/proof scenes use dated factual cards and contrasting concepts, not invented diagrams of the actual proof.

## Composition and motion contract

- Canvas: fixed 16:9 logical frame, UHD 3840×2160 at 60 fps final default from `config/rendering.yaml`; resolution-independent placement and 5% safe area. Preserve existing storyboard palette (gold arithmetic, cyan real/trend, lavender zeros/imaginary, coral hypothetical); use project-level theme override when implementing, not a global change to other videos. DejaVu Sans and MathTex. Main labels at least 32 px at 1080p where possible. No copied mascots or branding.
- One active mathematical relationship at a time. Use center canvas for object demonstrations; for two linked graphs use equal-width left/right panels with shared vertical alignment, or stacked plots for a shared x-axis. Keep labels near objects. Equations occupy a fixed top or lower strip only when needed. Avoid full-screen text while a useful visual can remain.
- Continuity anchors in storyboard.yaml are named boundary snapshots: preserve object positions, colors, scale, camera and visible labels across scene boundaries; each planned scene remains independently renderable. Construct the next scene's start from the previous anchor, without inheriting runtime objects. Record explicit entry/exit frame specs when implementing; if continuity cannot be literal use intentional match cut, documented in QA.
- Use slow-in/slow-out for re-layout and camera zooms; linear parameter motion when time/phase is a mathematical variable; no easing-induced distortion of plotted parameters. For word cues use cumulative frame rounding and let important visual changes occur on cue, not after long entrances. Cues are TTS metadata; check against audio. Do not insert extra narration or change source intervals.
- Existing paragraph boundaries define shot windows; exact selected word cues remain authoritative. Within each window plan animation durations around speech and leave brief reading holds. New audience questions in choreography are visual prompts or unspoken design intent, not new voiceover.
- All existing scene-end pause durations remain fixed. Use pauses for a new prediction, replay, cursor movement, or numerical comparison; complete outgoing anchor before next scene. Do not hold a frame purely to meet 44 minutes. If an experiment cannot fit, simplify within the slot.
- Scene-level choreography is the refined execution plan and supersedes earlier general beat instructions on conflicts. Original beat text provides narration, mathematical details and exact trigger anchors. All on-screen equations and curves require independent computation/verification. Never conflate π, ψ and ψ₀, finite samples with universal proof, or analytic continuation with summing a divergent series.

## Prototype gate (before production)

1. s29: precompute exact ψ₀ and truncated explicit formula for 1,5,20,50 zero pairs; fixed x range, midpoint, overshoot, error inset. Reuse mathematical data and motif in s01 and s41.
2. s17–s18: shared parameter tracker, rotating/scaling arrows, sampled input/output map, finite sum comparison, no evaluation through pole. Render continuous handoff.
3. s12: exponent-choice puzzle (12,30,45), readable factor rows, unique factorisation and visible finite product limitations.

Review low-res rendered clips in motion, inspect start/end frames and all cue-critical intermediate frames, check readability at the configured preview and final resolutions (1080p-equivalent text size is a reference, not a hardcoded pixel size), check exact values and domain conditions, and listen for audio alignment. Ask a viewer to explain the core idea from the picture without the audio: the picture should convey the relationship, not merely display text. A pass in the timing validator is necessary but does not establish pedagogical or visual quality. Do not mark prototypes complete until rendered and reviewed.

## Source and factual policy

Mathematical sources remain the existing source register; the three 3Blue1Brown pages above are teaching references only. Recheck dated proof/prize statements before publishing. No script or timing changes in this revision.

## Seamless transition contract (revision 3)

[transitions.md](transitions.md) and [transitions.json](transitions.json) specify all 40 boundary compositions, motion windows and incoming continuations. These override prior boundary choreography where conflicting. Reserve motion inside existing pauses, construct one shared anchor factory per boundary, land before the cut and reconstruct the exact pose in the next scene. Treat semantic match cuts as analogies, never mathematical equivalences. Prototype paired scenes and inspect the splice, not just individual scenes. The shared anchor layouts are planned geometry targets, not rendered frame guarantees.

## Implemented visual foundation

The project's `theme.yaml` is the renderer's explicit palette override. `qa01` and `qa02` are diagnostic design-calibration scenes, not documentary scenes. Their rendered appearance must be approved before full scene development. Use the shared typography, tiles, axes, and normalized layout helpers. Parallel renders use the configured scene worker count, independent media caches and output locks; no shared mutable scene state.

## Implemented transition foundation

QA03→QA04 is a short independent diagnostic using the same prime-cursor anchor factory. It exercises semantic object transforms and settled-boundary pixel QA. The 40 production handoffs still require individual anchor factories and visual approval; no production scene timing is modified. See docs/workflow.md for commands.

## Implemented timing foundation

Use the tracked frame schedules and ScheduledMathScene for narration-aligned production scenes. QA05 tests actual Euler-product word cues at preview and 60fps, with optional local narrated playback. Keep every transition within the existing pause. No storyboard or narration changes.
