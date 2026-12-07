# Project handoff

Updated: 2026-12-07. Read PROJECT_PREFERENCES.md and AGENTS.md first. Repository: Subhrajyoti-Dutta/math-videos, main. Local workspace: ~/Code/math-videos, Fedora, Python 3.14 .venv.

## State

- Video 001 (Riemann Hypothesis) has research, sources, a six-chapter script, 41 planned production scenes, 206 narration beats, 87 word cues and 40 planned transitions. The tracked storyboard targets 2640s, from measured Ava narration 2310.064s plus visual holds 329.936s. Narration and timestamp files are local/ignored. Do not overwrite or pretend that these timestamps are Andrew's.
- Shared rendering profiles (4K60, eight workers), mathematical data cache, visual components, anchor transition engine and narration frame scheduling are implemented. Diagnostic scenes s00 and qa01–qa05 are registered; production scenes are still planned. Latest checked pre-pacing CI at commit 504974e24179e88261712152beee2b65c57cace5 passed. Real 4K performance and human visual/audio approval are separate gates.
- Owner selected Andrew audition 08 (-5Hz, -8%). Latest clarification: retain the approved speech speed; increase only the minimum thinking gaps. Owner approved baseline targets and requested dynamic content-dependent holds, including long pauses during mathematical demonstrations. Baseline targets: ordinary 0.60s, explanation 1.00s, reveal 1.80s, question 1.40s, concept 1.20s. Reuse existing synthesized thought groups; do not time-stretch or slow articulation. Exact provider ShortName must come from the local audition report or explicit verified selection. Production config/narration.yaml intentionally remains Ava until full narration migration is authorized and pacing is approved.
- Current stage: audiovisual direction/pacing. config/pacing.yaml and video 001 pacing_preview.yaml specify the new prototype. The opening preview now includes proposed visual budgets of 2.5s for observing waves, 5s for the reveal, and 2.5s for the prime-power question. These budgets are estimates to review against animation, not measured render durations. The preview is isolated under audio/pacing_preview; use the dry comparison and paced version, optionally with a licensed local music track. No production narration or storyboard has changed.
- Script editorial review completed: see videos/001_riemann_hypothesis/script_editorial_review.md. Recommend a targeted spoken-language revision and separate content-dependent pause plan, especially Euler puzzles, complex rotation, contour/explicit formula, reconstruction and Lagarias. Preserve chapter structure and current spoken script until the editorial revision is approved. Dated claims need fresh verification before recording. The preference brief now includes scriptwriting requirements.
- Reusable outro and topic-specific bridge are required. No fixed layout or final script/music approval yet. YouTube Studio allowed positions must be checked before approval.

## Resume in this order

1. Pull main, activate existing .venv, read the current preference brief and inspect CI.
2. Run python -m pipeline.preview_pacing 001 and listen to the comparison. If audition report is missing, use --voice only with the exact ShortName actually heard in sample 08. Optionally add a licensed track using --music and --music-rights. Confirm rhythm, voice, music and revisions with owner.
3. Use the script editorial review to prepare a targeted revised spoken draft and author the complete editorial pause plan for all chapters, tying extended holds to concrete mathematical motion, comparison or thinking time; review actual motion and refine before locking the final timeline. Preserve stable paragraph/scene IDs where possible. Generate new full Andrew narration and regenerate source word timestamps with inserted pauses; validate audio sample counts and verify alignment. Do not reuse stale Ava timestamps or silently stretch speech. Preserve the old working audio until new output passes.
4. Realign all storyboard beat/shot/cue/transition intervals against the actual new audio, retaining the semantic visual designs. Review resulting runtime, not a forced 44-minute target. Decide how much earlier scene-end visual hold can move into thinking pauses without sacrificing transitions.
5. Approve an original reusable outro: fixed shared anchor, fixed animation/narration, real YouTube Studio end-screen overlay/template validation, topic-specific bridge and duration decision. Keep source/rights for music and voice.
6. Build connected production prototypes (S05–08, S12–13, S17–18, S27–30), review paired clips with narration/music; then full scene production, rendered QA, and final assembly. Do not mark planned scenes complete.

## Verification

Run the repository's saved validators, not temporary pasted scripts. See docs/workflow.md for commands. Check actual GitHub CI rather than assuming it passed. Track unresolved failures and decisions here as implementation advances.
