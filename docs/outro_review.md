# Universal outro candidate v2

The fixed 18-second outro is separate from the compact 1481.233-second topic timeline. It uses the same original mathematical identity in every video: two rotating complex vectors trace the closed curve z(t)=R(e^{it}+0.45e^{-2it}), then the curve becomes a small decorative upper-left mark beside "Stay curious." This is a geometric visual motif, not a claim that the topic's mathematics is equivalent to the curve. The candidate uses the owner's exact Andrew voice from the compact bundle and Cylinder One as a proposed recurring theme.

## Choreography and real end screens

- 0–4s: two rotating vectors and their computed curve. A topic-specific bridge should arrive at the canonical outro_entry_v1 composition before this clip starts.
- 4–5s: traced curve travels to the header; remaining construction disappears.
- 5–18s: header remains still in the upper-left; left-middle clear area is reserved for the real Subscribe element (channel avatar) and the right column for two equal stacked videos. Narration starts at 5.2s, measured speech must fit before the final two-second reserve.
- No fake recommendation thumbnails, clickable buttons, logos or subscription icons are baked into the video.
- YouTube's official guidance: last 5–20 seconds, at most four elements for 16:9, minimum video length 25s, adjustable element placement with snap grid. Source: https://support.google.com/youtube/answer/6388789 (checked 2026-12-07).
- Owner explicitly requires two video recommendations and a channel-logo Subscribe element. Chosen design: two stacked videos on the right, avatar on the left. The official editor permits drag placement with snap guides; exact bounds are not published. A third-party documented Studio example of stacked right appears in https://assets.churchofjesuschrist.org/cb/41/cb41f263f75d11ee82b2eeeeac1ea2a69cf77901/closing_slate_guidelines.pdf?lang=eng#page=11 (indexed text/visual description; direct screenshot retrieval failed). This is supporting evidence for the arrangement, not a current coordinate specification. Our provisional normalized targets and larger clear zones are in outro.yaml.
- Do not bake cards, circular avatar or their labels into the clean render. The actual Subscribe element uses the channel identity. The mathematical mark above it is decorative, not a substitute for the avatar.
- Upload the generated 30-second 03_studio_test_ONLY.mp4 as an unlisted calibration video (not the final 18-second outro, which is too short to qualify alone). It adds a 12-second lead; actual outro begins at 12s, overlays should start at 17s. Choose two Video elements and one Subscribe element via template or manual add, use snap guides, and place the videos stacked right and Subscribe left within the reserved areas. Use studio_layout_guide.svg as a separate reference, never as the rendered background. Choose actual eligible videos; preview and save only if they fit. Share an editor screenshot with the grid and all three elements visible so exact positions can be measured. If Studio rejects our proposed positions or sizes, use the actual permitted positions and adjust the artwork. Check mobile and desktop. No final approval without that step. 
- For the first upload, if no other channel video exists, do not link to a nonexistent video. A subscribe-only end screen or delayed video recommendation is appropriate, but the fixed narration's invitation to another video may be premature. Review this before locking the universal narration or publishing the first upload.

## Topic-specific bridge contract

The reusable anchor factory is shared/branding/outro_scene.py:entry_anchor(). It constructs a fresh guide circle, two vector segments and endpoint in the fixed brand theme. The Riemann finale should preserve the independently calculated staircase and finite-reconstruction caveat through the final spoken conclusion. Then use its existing concluding reserve to transition from the mathematical wave/phasor motif to this **branding construction**, not pretend that the staircase mathematically equals it. The final scene's existing end_credits semantic exit is a legacy planning name; the actual production handoff must be outro_entry_v1 with the same palette and geometry. No production s41 animation exists yet. The bridge is a contract, not a rendered or approved transition. Validate the paired last/first frames and actual motion before accepting it. Other topics must author their own semantic bridge to the same fixed entry state.

## Local review

```sh
python -m pipeline.preview_outro 001
python -m pipeline.preview_outro 001 --validate
```

Uses the configured preview profile (540p30 by default), existing approved Andrew ShortName, unchanged pitch/rate, separately cached outro speech and downloaded Cylinder One. Produces two MP4 comparisons (voice only and proposed music mix) in .cache/outro/review-*/ plus a JSON report, rights credits and actual anchor state. The original compact audio/timeline and music audition assets remain untouched. `--final` uses configured 4K60, but is still a review candidate. Check the real clip, narration, musical level, and the Studio overlay before approving. Once approved, pin exact audio/video hashes and reuse the fixed master across videos; do not generate a different outro for every topic. 
