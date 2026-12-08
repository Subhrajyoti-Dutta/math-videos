# Compact edition (preserved previous candidate)

**Editorial supersession, 2026-12-07:** Owner rejected compressed storytelling after reviewing the expanded render. Preserve this edition and its generated assets for reference; do not continue production here. See [documentary edition](../../documentary/README.md).

The owner requested 20–25 minutes including the shared outro, without losing substantive mathematical and historical information. Editorial pass 6 refines original discovery-led teaching and audiovisual rhythm. The longer 5,854-word script and validated 45:42 Andrew timeline remain unchanged.

- 2958 spoken words, 85 thought groups, 44 specific planned demonstration holds, 41 semantic scenes, six chapters, all 206 legacy paragraphs mapped.
- Runtime planning estimate including proposed outro: 1496.2s (24.94 minutes). Legacy measured PCM per word ≈ 0.389s; estimated speech 1150.7s, minimum gap budget 189.6s (includes natural gaps), legacy transition reserve 130.326s, legacy ending reserve 7.547s, proposed outro 18s. Not a measured runtime or guaranteed upper bound. Reassess after synthesis and playback; necessary reading/animation time must not be sacrificed.
- Pacing plan distinguishes animation during speech from deliberate silent phases. Scene-specific teaching goals, music direction and named anchors are authored. Music track, final mix and outro remain unapproved.
- Read teaching_review.md and information_ledger.md. Required on-screen information is binding; preserve all mathematical conditions and source-linked historical details. Structural mapping is not a guarantee of complete information equivalence.
- Dated claims are inherited, not newly verified. Review recording_source_review.md and recheck before recording/release; A4 direct access previously unresolved.
- Validate with python -m pipeline.validate_compact_edition 001. Next: compact-specific synthesis and measured retiming; do not reuse old narration or cue times. Preserve all earlier audio and source files.

## Generate the compact audio review candidate

```sh
python -m pipeline.generate_paced_narration 001 --edition compact --acknowledge-source-review
python -m pipeline.validate_all 001 --stage compact-audio
```

Uses the approved local Andrew audition and unchanged pitch/rate. Audio goes into audio/andrew_compact/review-*/; matching full-edition/preview cache entries are copied, not modified. The full audio remains intact. Review compact_review.json: actual PCM duration, editorial gaps, contiguous source slices, estimated total including preserved transition reserve and proposed outro, and any visual hold shortfalls. This is not a production storyboard. New measured word cues, shot windows, actual visual readability, music and outro approval remain subsequent stages. Acknowledgement refers to recording_source_review.md and its unresolved sources; internal review only.

## Measured compact alignment

After successful local synthesis, run `python -m pipeline.validate_all 001 --stage compact-timing`. The module validates actual compact PCM and metadata, binds separately authored word cues, and generates a new storyboard, transitions, 30/60fps schedules and review report in the bundle's alignment/ folder. Source samples are untouched. Scene-end padding is computed on a common 30fps grid (exact at 60fps); preserve full authored gaps before transition motion, with at least three settled preview frames. Old transition reserves remain the total budget. Required phase-start events must be executed in timed scenes. This is a timing candidate, not an activated production render or acoustic alignment guarantee. No TTS regeneration needed.
