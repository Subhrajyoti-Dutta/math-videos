# Universal outro candidate v1

The fixed 18-second outro is separate from the compact 1481.233-second topic timeline. It uses the same original mathematical identity in every video: two rotating complex vectors trace the closed curve z(t)=R(e^{it}+0.45e^{-2it}), then the curve becomes a small header mark beside "Stay curious." This is a geometric visual motif, not a claim that the topic's mathematics is equivalent to the curve. The candidate uses the owner's exact Andrew voice from the compact bundle and Cylinder One as a proposed recurring theme.

## Choreography and real end screens

- 0–4s: two rotating vectors and their computed curve. A topic-specific bridge should arrive at the canonical outro_entry_v1 composition before this clip starts.
- 4–5s: traced curve travels to the header; remaining construction disappears.
- 5–18s: header remains still; broad lower canvas stays clear for actual Studio elements. Narration starts at 5.2s, measured speech must fit before the final two-second reserve.
- No fake recommendation thumbnails, clickable buttons, logos or subscription icons are baked into the video.
- YouTube's official guidance: last 5–20 seconds, at most four elements for 16:9, minimum video length 25s, adjustable element placement with snap grid. Source: https://support.google.com/youtube/answer/6388789 (checked 2026-12-07).
- Our reserved regions are **design proposals**, not verified Studio bounds. Upload a full video or a separate unlisted test clip at least 25s long, use the actual editor template, snap grid and playback preview. Check desktop/mobile readability and revise header/clear regions if needed. Do not mark the layout approved before that check.
- For the first upload, if no other channel video exists, do not link to a nonexistent video. A subscribe-only end screen or delayed video recommendation is appropriate, but the fixed narration's invitation to another video may be premature. Review this before locking the universal narration or publishing the first upload.

## Topic-specific bridge contract

The reusable anchor factory is shared/branding/outro_scene.py:entry_anchor(). It constructs a fresh guide circle, two vector segments and endpoint in the fixed brand theme. The Riemann finale should preserve the independently calculated staircase and finite-reconstruction caveat through the final spoken conclusion. Then use its existing concluding reserve to transition from the mathematical wave/phasor motif to this **branding construction**, not pretend that the staircase mathematically equals it. The final scene's existing end_credits semantic exit is a legacy planning name; the actual production handoff must be outro_entry_v1 with the same palette and geometry. No production s41 animation exists yet. The bridge is a contract, not a rendered or approved transition. Validate the paired last/first frames and actual motion before accepting it. Other topics must author their own semantic bridge to the same fixed entry state.

## Local review

```sh
python -m pipeline.preview_outro 001
python -m pipeline.preview_outro 001 --validate
```

Uses the configured preview profile (540p30 by default), existing approved Andrew ShortName, unchanged pitch/rate, separately cached outro speech and downloaded Cylinder One. Produces two MP4 comparisons (voice only and proposed music mix) in .cache/outro/review-*/ plus a JSON report, rights credits and actual anchor state. The original compact audio/timeline and music audition assets remain untouched. `--final` uses configured 4K60, but is still a review candidate. Check the real clip, narration, musical level, and the Studio overlay before approving. Once approved, pin exact audio/video hashes and reuse the fixed master across videos; do not generate a different outro for every topic. 
