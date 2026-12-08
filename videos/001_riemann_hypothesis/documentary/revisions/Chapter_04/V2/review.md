# Chapter 4 editorial review V2

Owner feedback after narrated playback, 2026-12-08: too difficult, inadequate visual explanation of prime-power weights, derivative and local singular term; skipping calculus is not acceptable. The first narrated Chapter 4 version is rejected for comprehension, not for rendering or mathematical data.

## Revision scope

- 1424 → 3892 spoken words; 48 shot cues; 21 observation holds (42s planned). At an assumed effective 140–160 words/minute, narration and ordinary gaps may be roughly 24–28 minutes, not a measured runtime. No cap; derive timing from actual PCM.
- Six stable beat IDs d16–d21 and all canonical entry/exit names retained. No edits to previous chapters or research files. No changes to the old canonical JSON, script, storyboard, scenes or existing generated media at this review gate.
- The new script and visual storyboard are generated from chapter.json in this candidate directory. Do not use the rejected canonical Chapter 4 for new production playback. Do not simply replace its narration while leaving old cue-dependent scene code intact. Promote only after editorial review and synchronized scene/cue/timing implementation; synthesize only changed Chapter 4 speech with existing approved settings and reusable cache. Validate unaffected audio identities and preserve prior previews.

## Specific comprehension gates

1. d16: distinguish ordinary counting, one weight, accumulated total; explain why 4 and 8 have the same weight while 6 has zero.
2. d17: derive the logarithmic derivative for p=2 with signs, then generalize; animate geometric expansion and coefficient extraction; derive −m/(s−ρ) via f(s)=s−3, f(s)=(s−3)^2 and local factorization with analytic nonzero g. The singular part is not the whole function. The symbol is Greek rho, not a prime p.
3. d18: build x/n and the inverse-Mellin/Perron step kernel; show one pole's integral using circular motion, explain left/right closure and the midpoint using the vertical-line integral. Illustrate the residue theorem, then identify contributions at 1, ρ, 0, and negative even integers. Finite contours are schematic; the full contour estimates, exchanges of limits, and proof of the explicit formula are not supplied. Symmetric-height zero sum counts multiplicity.
4. d19: keep x^ρ distinct from −x^ρ/ρ; demonstrate the actual multiplier, conjugate addition, real trace and envelope. Frequencies are with respect to ln x.
5. d20: actual 0/1/5/20/50 truncations; independent exact staircase; midpoint convention, overshoot, no false monotonic convergence.
6. d21: show numeric growth ratios, hypothetical quartet and actual residual. Distinguish one correction from a bound on the whole sum; explain ε and eventual constants before big-O.

## Mathematical sources and verification

- B1: https://dlmf.nist.gov/25.2 — Euler product domain, simple pole at 1, continuation.
- B4: https://dlmf.nist.gov/25.16 — weighted counting definition, prime number theorem and RH-equivalent bound for every ε>0.
- B6: https://terrytao.wordpress.com/2021/02/12/246b-notes-4-the-riemann-zeta-function-and-the-prime-number-theorem/ — logarithmic derivative, Perron formula and explicit-formula contour argument; standard complex-analysis reasoning for residue visualization.
- B3/B13: existing source register for zeros, symmetry and classical bounds. Special value ζ'(0)/ζ(0)=ln(2π) is established in the existing explicit-formula research; include its provenance rather than claiming the animation proves it.

Editorial cue uniqueness, order, pause placement and chapter anchors checked when preparing this candidate. No actual synthesis, render or timing validation performed; owner approval and full mathematical/visual playback QA remain required.
