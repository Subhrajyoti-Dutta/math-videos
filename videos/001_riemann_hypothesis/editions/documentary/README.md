# Documentary edition: the hidden pattern behind prime numbers

**Status: editorial review; not yet approved for audio synthesis or rendering.**

This is a full original narrative restart, following the owner's decision that the 25-minute cut was too compressed and incoherent. The full legacy version and compact edition are preserved. The new aim is a documentary that motivates the mathematical journey rather than racing through a syllabus.

| Chapter | Narrative destination |
| --- | --- |
| 1. A pattern nobody put there | A strange staircase reconstructed from waves; primes, multiplication, distribution, and missing information |
| 2. The sum that contains every prime | Infinity, Basel, zeta as a function of s, concrete integer choices before Euler's product |
| 3. A function that leaves the number line | Complex arrows, actual mappings, continuation, and the precise critical-line statement |
| 4. The hidden rhythm | Weighted prime count, an accessible explanation of extraction, actual wave reconstruction, and why one half matters |
| 5. A century and a half of obsession | Evidence, history, prize, and a separately dated account of the November/December 2026 formal-proof development |
| 6. What the pattern means | Consequences, related functions, and emotional return to the opening |

5,902 words. 25 sequences, 127 shot cues, 49 designed observation holds totaling 206 seconds. The previous measured narration articulation baseline was ~0.389 seconds per word, suggesting ~38.3 minutes of spoken audio before pauses. Adding proposed observation holds and an 18-second outro gives ~42 minutes before remaining natural/editorial gaps and transition allocations. Rough expectation ~43–46 minutes, not a measured runtime and not a target to enforce by compression. Adjust after measured synthesis and playback; never cut an important connection to fit 45 minutes.

## Files
- [Narration](script.md): complete spoken prose, six chapters, 25 beats.
- [Shot-by-shot storyboard](storyboard.md): cue-triggered action, observation holds, entry/exit visual identities, mathematical guardrails.
- [Reference analysis](reference_analysis.md): comparison of uploaded reference timestamps and previous editions; editorial principles.
- [Source review](source_review.md): direct primary sources, limits, and publication gate.
- `chapters/ch01.json` through `ch06.json`: canonical structured content; `summary.json` contains counts. Markdown is derived reading copy, not a separate editable source.
- [Production brief](production_brief.md): animation quality and narrative acceptance criteria; decisions about scope.

Validate the editorial package with `python -m pipeline.validate_documentary 001`. Do not use the legacy or compact narration command for this edition. New TTS inputs, exact measured cue timing, audio bundle paths and Manim implementations are intentionally not activated. The old renders, audio and mathematical data remain available.

Next gate: review script and storyboard. After editorial approval, generate a small representative voice audition and animatic (opening and Euler-product bridge), not a full narration regeneration. Update the isolated pipeline only after approval. Recheck d23 source status before recording and publication.


### Isolated documentary listening audition

After the owner's successful editorial validator output, prepare only d01, d07 and the connected d09–d10 bridge with `python -m pipeline.audition_documentary 001`. Uses the approved Andrew settings and an independent ignored `audio/documentary_auditions/` cache, preserves the exact canonical spoken text, splits only at authored sentence-end observation holds or beat boundaries, and produces natural (no added silence) and planned-pause versions from identical provider PCM. Listen to natural first; planned silent holds are placeholders for missing visual demonstrations. This is not full script approval, music scoring, animatic or measured production alignment. No previous audio is overwritten; do not generate full documentary narration until the owner approves the narrative and sample listening. Existing automatic logging applies.
