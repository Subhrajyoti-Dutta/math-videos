# Seamless transitions | Revision 3

**Status: planned, not rendered.** 40 transitions, 20 hero transitions. 130.326s reserved inside the existing 329.936s visual-pause budget. Narration, cues, scene IDs and runtime remain unchanged.

## Creative and engineering contract

Make the documentary one evolving mathematical canvas. Use genuine object correspondences, matching mathematical glyphs, linked data and parameter-driven transforms. For topic changes use explicitly labeled conceptual matches rather than implying an identity. Avoid decorative wipes, random particles and spins.

All boundary windows are owned by the outgoing scene. Complete the motion by motion_end, settle for the remaining 0.1s, then start the next scene from the exact same shared anchor factory. Preserve geometry, semantic IDs, labels, z-order, camera, plot scales, sampled data, palette and font; fit within normalized bounding boxes with 5% safe margins. Incoming motion continues on existing spoken cues. Compress earlier silent experiments within their remaining budget if needed; never change narration timing. Quantize cumulative boundaries at actual render fps (storyboard proposes 30fps, current render config is 60fps; resolve before rendering). Do not play a transition twice or insert duplicate frames.

Use smooth easing for visual relayout; linear trackers for meaningful mathematical parameters; explicit copies and groups for one-to-many and many-to-one MathTex transforms. Do not interpolate unrelated computed curves as mathematical identities. Each planned anchor is a layout target, not a rendered image. Inspect paired clips, exact pre-encode anchor state, last/first decoded frames and several frames on either side. Require no flash, clipping, label overlap or unintended motion discontinuity. Record local QA; human playback remains required.

## Transition map

| ID | Boundary | Reserved window | Priority | Transformation |
|---|---|---|---|---|
| t01 | s01 → s02 | 00:57.232–01:01.432 | hero | Reverse zoom: staircase to integers |
| t02 | s02 → s03 | 01:44.218–01:48.418 | hero | Spiral to factor tree |
| t03 | s03 → s04 | 02:28.673–02:31.173 | standard | Factor leaves to finite list |
| t04 | s04 → s05 | 03:09.697–03:12.197 | standard | Euclid to open number line |
| t05 | s05 → s06 | 04:09.047–04:13.247 | hero | Prime cursor to staircase |
| t06 | s06 → s07 | 05:08.091–05:10.591 | standard | Staircase to density |
| t07 | s07 → s08 | 06:26.955–06:31.155 | hero | Gap arrow to residual curve |
| t08 | s08 → s09 | 07:00.304–07:02.804 | standard | Residual to unit interval |
| t09 | s09 → s10 | 08:12.332–08:14.832 | standard | Harmonic to reciprocal squares |
| t10 | s10 → s11 | 09:40.825–09:45.025 | hero | Sum to prime-power subset |
| t11 | s11 → s12 | 10:44.857–10:47.357 | standard | Geometric factors to selector |
| t12 | s12 → s13 | 12:00.662–12:04.862 | hero | Exponent choices to Euler identity |
| t13 | s13 → s14 | 13:15.461–13:19.661 | hero | Euler domain to real axis |
| t14 | s14 → s15 | 14:23.615–14:26.115 | standard | i to complex multiplication |
| t15 | s15 → s16 | 15:35.885–15:38.385 | standard | Polar vector to Euler phasor |
| t16 | s16 → s17 | 16:10.074–16:14.274 | hero | Unit phasor to complex power |
| t17 | s17 → s18 | 17:24.482–17:28.682 | hero | Term arrows to complex sum |
| t18 | s18 → s19 | 18:22.517–18:25.017 | standard | Convergence barrier to geometric disk |
| t19 | s19 → s20 | 19:39.045–19:41.545 | standard | Geometric example to η |
| t20 | s20 → s21 | 20:38.001–20:42.167 | hero | Continuation to symmetry |
| t21 | s21 → s22 | 21:36.822–21:39.322 | standard | Symmetry to zero search |
| t22 | s22 → s23 | 22:18.342–22:20.842 | standard | Trivial zeros to strip |
| t23 | s23 → s24 | 23:34.818–23:39.018 | hero | Critical line to prime staircase |
| t24 | s24 → s25 | 24:50.982–24:55.182 | hero | Weighted jumps to coefficients |
| t25 | s25 → s26 | 26:05.682–26:09.882 | hero | Log derivative to contour |
| t26 | s26 → s27 | 27:19.319–27:23.519 | hero | Residues to explicit formula |
| t27 | s27 → s28 | 28:05.309–28:09.509 | hero | Zero term to rotating vector |
| t28 | s28 → s29 | 29:24.499–29:28.699 | hero | Wave bank to reconstruction |
| t29 | s29 → s30 | 30:40.530–30:44.730 | hero | Reconstruction to real-part question |
| t30 | s30 → s31 | 32:02.218–32:06.418 | hero | Growth envelopes to error bound |
| t31 | s31 → s32 | 33:35.306–33:37.806 | standard | Math bridge to history |
| t32 | s32 → s33 | 34:37.040–34:38.825 | standard | Proportion to finite evidence |
| t33 | s33 → s34 | 35:41.349–35:43.730 | standard | Finite evidence to prize goal |
| t34 | s34 → s35 | 36:42.514–36:44.895 | standard | Preprint to announcement |
| t35 | s35 → s36 | 37:39.281–37:41.066 | standard | Proof to independent checking |
| t36 | s36 → s37 | 39:02.794–39:05.175 | standard | Verification to prize status |
| t37 | s37 → s38 | 39:57.461–39:59.842 | hero | History back to mathematics |
| t38 | s38 → s39 | 40:56.441–40:58.941 | standard | Residue classes to divisors |
| t39 | s39 → s40 | 41:52.121–41:54.621 | standard | Arithmetic criterion to zero gaps |
| t40 | s40 → s41 | 42:41.635–42:45.801 | hero | Full-circle return to opening |

## Detailed choreography

### T01 · s01 → s02: Reverse zoom: staircase to integers

**Motion:** 00:57.232–01:01.332; settle until 01:01.432. **Shared anchor:** `prime_row_1_30`.

**Outgoing:** Follow the staircase cursor down to its x-axis; enlarge the original tick glyphs into tiles as the curve recedes. Relabel prime powers by actual primality.

**Boundary state:** `integer_row` at (0.5, 0.51), maximum box (0.86 × 0.14). Ordered tiles 1–30, primes gold, 1 neutral.

**Incoming:** Keep row fixed; isolate 1–5 on the first spoken cue, classify each without resetting the camera.

**Mathematical/visual guard:** Prime powers are not all prime.

### T02 · s02 → s03: Spiral to factor tree

**Motion:** 01:44.218–01:48.318; settle until 01:48.418. **Shared anchor:** `prime_tiles_factor_60`.

**Outgoing:** Zoom into the actual Ulam spiral, lift 2,3,5 from their locations and bring 60 from its numbered position to center. Keep fine origin tracks during motion.

**Boundary state:** `factor_seed` at (0.5, 0.48), maximum box (0.8 × 0.52). 60 tile above gold 2,3,5 tiles.

**Incoming:** Grow both factor trees from the same 60 tile; reuse gold prime leaf identities.

**Mathematical/visual guard:** 60 composite; prime set not yet factorization.

### T03 · s03 → s04: Factor leaves to finite list

**Motion:** 02:28.673–02:31.073; settle until 02:31.173. **Shared anchor:** `factor_leaf_row`.

**Outgoing:** Align matching leaves of the two trees, then retract their branches, retaining multiplicities.

**Boundary state:** `factor_leaves` at (0.5, 0.48), maximum box (0.54 × 0.15). Four aligned tiles 2,2,3,5 with 60 label.

**Incoming:** When changing to a distinct prime list, merge duplicate 2 explicitly and extend symbolically p1…pk.

**Mathematical/visual guard:** Multiset versus set.

### T04 · s04 → s05: Euclid to open number line

**Motion:** 03:09.697–03:12.097; settle until 03:12.197. **Shared anchor:** `prime_line_open_end`.

**Outgoing:** Retract product brackets into ticks; leave unlisted divisor q in a symbolic callout, extend arrow beyond frame.

**Boundary state:** `open_line` at (0.5, 0.57), maximum box (0.84 × 0.12). Number line with arrow and sparse labeled primes.

**Incoming:** Track along line to 11,13,23,29, grow gap brackets from intervals.

**Mathematical/visual guard:** q not necessarily next prime.

### T05 · s05 → s06: Prime cursor to staircase

**Motion:** 04:09.047–04:13.147; settle until 04:13.247. **Shared anchor:** `gap_cursor_line`.

**Outgoing:** Collapse factorial tiles to integer positions, zoom back to actual small prime row, turn gap bracket edge into vertical cursor.

**Boundary state:** `prime_cursor` at (0.5, 0.68), maximum box (0.84 × 0.18). Prime-marked number line, cursor at left, graph space above.

**Incoming:** Every gold prime crossed raises a vertical unit step at identical x; draw horizontal segments between jumps on same canvas.

**Mathematical/visual guard:** Counts only primes, right-continuous π.

### T06 · s06 → s07: Staircase to density

**Motion:** 05:08.091–05:10.491; settle until 05:10.591. **Shared anchor:** `pi_curve_1e6`.

**Outgoing:** Zoom continuously out while explicit ticks change scale; keep a small individual-step inset attached by guides.

**Boundary state:** `pi_plot` at (0.5, 0.48), maximum box (0.8 × 0.58). π plot to 10^6 and magnified step inset.

**Incoming:** Slide a transparent window over plot, motivate density from local counts before overlaying smooth trend.

**Mathematical/visual guard:** Disclose sampling, no exact continuous staircase.

### T07 · s07 → s08: Gap arrow to residual curve

**Motion:** 06:26.955–06:31.055; settle until 06:31.155. **Shared anchor:** `pi_li_overlay`.

**Outgoing:** Accumulate density slices into cyan curve, overlay gold staircase, draw signed separation arrow at verified x.

**Boundary state:** `pi_li` at (0.5, 0.43), maximum box (0.8 × 0.55). π and li on same axes, signed gap arrow.

**Incoming:** On subtraction cue, translate signed arrow to residual axis and trace its endpoint as x moves; upper plot remains faint.

**Mathematical/visual guard:** π−li, not ψ−x; preserve sign.

### T08 · s08 → s09: Residual to unit interval

**Motion:** 07:00.304–07:02.704; settle until 07:02.804. **Shared anchor:** `residual_trace`.

**Outgoing:** Dim residual trace, isolate straight horizontal baseline, retain label through pause.

**Boundary state:** `residual_axis` at (0.5, 0.53), maximum box (0.8 × 0.27). Residual trace and labeled zero baseline.

**Incoming:** Match horizontal line to new unit interval and wall, explicitly replace labels as a simpler new topic.

**Mathematical/visual guard:** Conceptual match cut, no mathematical equality.

### T09 · s09 → s10: Harmonic to reciprocal squares

**Motion:** 08:12.332–08:14.732; settle until 08:14.832. **Shared anchor:** `convergent_series_tiles`.

**Outgoing:** Return grouped harmonic tiles to ordered denominator row, set aside brackets.

**Boundary state:** `reciprocal_row` at (0.5, 0.5), maximum box (0.82 × 0.16). Ordered reciprocal terms.

**Incoming:** Attach superscript 2 to each denominator on cue, recompute tile lengths and running total.

**Mathematical/visual guard:** Recompute lengths after value change.

### T10 · s10 → s11: Sum to prime-power subset

**Motion:** 09:40.825–09:44.925; settle until 09:45.025. **Shared anchor:** `zeta_sum_row`.

**Outgoing:** Return exponent to symbolic s while preserving index badges; magnify badges to make powers of 2 traceable.

**Boundary state:** `zeta_terms` at (0.5, 0.47), maximum box (0.86 × 0.16). Symbolic ζ terms and integer indices, Re(s)>1.

**Incoming:** Extract exact powers of 2 into second row, fold into geometric factor while original sum remains above.

**Mathematical/visual guard:** Subset not all ζ.

### T11 · s11 → s12: Geometric factors to selector

**Motion:** 10:44.857–10:47.257; settle until 10:47.357. **Shared anchor:** `prime_geometric_rows`.

**Outgoing:** Unfold collapsed fractions in reverse of original token morph; align exponent columns, retain prime colors.

**Boundary state:** `prime_rows` at (0.5, 0.48), maximum box (0.84 × 0.58). Prime rows 2,3,5,7 and k columns.

**Incoming:** Draw multiplication signs; send one chosen tile per row along paths to product slot.

**Mathematical/visual guard:** Finite prime set not full Euler product.

### T12 · s12 → s13: Exponent choices to Euler identity

**Motion:** 12:00.662–12:04.762; settle until 12:04.862. **Shared anchor:** `unique_tuple_product`.

**Outgoing:** Complete 45 puzzle, route tiles through multiplication slots, combine denominator glyphs; compact row headers into prime product.

**Boundary state:** `selected_product` at (0.5, 0.48), maximum box (0.86 × 0.42). 45 term and tuple (0,2,1) beside prime rows.

**Incoming:** Transform ordered integer terms to sum, row factors to product; reveal equality only with all-primes/domain conditions.

**Mathematical/visual guard:** Finite examples illustrate identity, not finite-product equality.

### T13 · s13 → s14: Euler domain to real axis

**Motion:** 13:15.461–13:19.561; settle until 13:19.661. **Shared anchor:** `zeta_domain_boundary`.

**Outgoing:** Recede domain mask, camera aligns with real axis retaining 0,1; Euler identity becomes small header.

**Boundary state:** `real_axis` at (0.5, 0.55), maximum box (0.84 × 0.1). Real axis with 0,1 and fading Re(s)>1 tag.

**Incoming:** Extend negative ticks for real-square problem; grow imaginary axis only at i introduction.

**Mathematical/visual guard:** No continuation implied by zoom.

### T14 · s14 → s15: i to complex multiplication

**Motion:** 14:23.615–14:26.015; settle until 14:26.115. **Shared anchor:** `imaginary_unit_plane`.

**Outgoing:** Replay quarter turns, trace arcs, return to i without changing origin or frame.

**Boundary state:** `i_vector` at (0.5, 0.49), maximum box (0.56 × 0.65). Equal-unit complex axes and arrow at i.

**Incoming:** Copy arrow in place, multiply by i by quarter turn, then vary starting point.

**Mathematical/visual guard:** Equal units, correct rotation.

### T15 · s15 → s16: Polar vector to Euler phasor

**Motion:** 15:35.885–15:38.285; settle until 15:38.385. **Shared anchor:** `polar_vector`.

**Outgoing:** Normalize nonzero example vector by modulus while retaining angle; grow circle around endpoint path.

**Boundary state:** `unit_arrow` at (0.5, 0.48), maximum box (0.54 × 0.65). Unit circle, arrow and angle θ.

**Incoming:** Draw projection guides from same endpoint; extend traces with θ and reveal cos/sin labels.

**Mathematical/visual guard:** Normalization changes magnitude.

### T16 · s16 → s17: Unit phasor to complex power

**Motion:** 16:10.074–16:14.174; settle until 16:14.274. **Shared anchor:** `unit_phasor_projection`.

**Outgoing:** Finish half-turn and settle into readable pose, arrow remains visual memory.

**Boundary state:** `phasor_projection` at (0.5, 0.48), maximum box (0.66 × 0.62). Unit arrow, synchronized traces and θ label.

**Incoming:** Duplicate arrow beside n^-s, scale length to n^-σ and rotate by −t log n; show trackers.

**Mathematical/visual guard:** Actual modulus and phase.

### T17 · s17 → s18: Term arrows to complex sum

**Motion:** 17:24.482–17:28.582; settle until 17:28.682. **Shared anchor:** `complex_term_arrows`.

**Outgoing:** Move computed arrows into parallel staging row without rotation or scaling; n labels follow.

**Boundary state:** `term_arrows` at (0.5, 0.49), maximum box (0.8 × 0.4). Individual term vectors at σ=2 and fixed valid t.

**Incoming:** Translate arrows head-to-tail in order; endpoint becomes finite-sum output marker, then split input and output planes.

**Mathematical/visual guard:** Translation preserves vectors; finite sum not exact ζ.

### T18 · s18 → s19: Convergence barrier to geometric disk

**Motion:** 18:22.517–18:24.917; settle until 18:25.017. **Shared anchor:** `dual_plane_domain`.

**Outgoing:** Move input safely near boundary; dim series engine, preserve axes and domain label.

**Boundary state:** `dual_plane` at (0.5, 0.5), maximum box (0.88 × 0.62). Input Re(s)>1, evaluated ζ output, linked markers.

**Incoming:** Introduce explicitly different geometric-series example using same panel layout, variable z and disk abs(z)<1 shown as separate domain.

**Mathematical/visual guard:** No half-plane/disk mathematical equivalence; avoid pole.

### T19 · s19 → s20: Geometric example to η

**Motion:** 19:39.045–19:41.445; settle until 19:41.545. **Shared anchor:** `continued_function_demo`.

**Outgoing:** Shrink two contrasting representations to inset, keep divergent sums distinct from rational value.

**Boundary state:** `continued_example` at (0.5, 0.48), maximum box (0.86 × 0.5). Divergence at z=2 versus rational extension −1.

**Incoming:** Bring ζ row back and alternate signs on even terms; reuse comparison layout to derive η relation.

**Mathematical/visual guard:** Analogy not ζ formula.

### T20 · s20 → s21: Continuation to symmetry

**Motion:** 20:38.001–20:42.067; settle until 20:42.167. **Shared anchor:** `continued_zeta_planes`.

**Outgoing:** Expand shaded evaluation domain while original-series mask stays narrower; move markers with computed values.

**Boundary state:** `continued_planes` at (0.5, 0.5), maximum box (0.88 × 0.62). Dual planes with strip, pole and valid sampled path.

**Incoming:** Shrink output plane, retain input; grow half-line mirror and label completed ξ symmetry.

**Mathematical/visual guard:** No evaluation across pole or quotient exceptions.

### T21 · s21 → s22: Symmetry to zero search

**Motion:** 21:36.822–21:39.222; settle until 21:39.322. **Shared anchor:** `critical_strip_empty`.

**Outgoing:** Reflect hypothetical quartet, then remove dots and guides, retain frame.

**Boundary state:** `empty_strip` at (0.5, 0.5), maximum box (0.6 × 0.7). Strip with 0,1 and faint half-line; no hypothetical dots.

**Incoming:** Define zero through output origin, then distinguish input coordinate with inset.

**Mathematical/visual guard:** Empty frame not absence of zeros.

### T22 · s22 → s23: Trivial zeros to strip

**Motion:** 22:18.342–22:20.742; settle until 22:20.842. **Shared anchor:** `zero_search_strip`.

**Outgoing:** Pin −2→0, pan toward strip leaving negative-even labels offscreen.

**Boundary state:** `zero_strip` at (0.5, 0.5), maximum box (0.66 × 0.72). Input strip and output origin inset.

**Incoming:** Reveal real computed nontrivial zero markers at their coordinates with projection guides.

**Mathematical/visual guard:** Never move actual zeros to false coordinates.

### T23 · s23 → s24: Critical line to prime staircase

**Motion:** 23:34.818–23:38.918; settle until 23:39.018. **Shared anchor:** `critical_line_question`.

**Outgoing:** Uniformly scale strip left; slide in same earlier gold staircase from right as a question.

**Boundary state:** `critical_pi` at (0.5, 0.48), maximum box (0.88 × 0.62). Left critical line and actual zeros, right π.

**Incoming:** Grow weighted jumps from actual prime marks; add prime powers on cue; retain line as inset.

**Mathematical/visual guard:** π and ψ distinct; no proof by morph.

### T24 · s24 → s25: Weighted jumps to coefficients

**Motion:** 24:50.982–24:55.082; settle until 24:55.182. **Shared anchor:** `weighted_staircase`.

**Outgoing:** Sweep cursor through 4,6,8,9, lower bars into coefficient row preserving n and value.

**Boundary state:** `lambda_bars` at (0.5, 0.49), maximum box (0.82 × 0.55). Λ(n) bars with log p labels, ψ inset.

**Incoming:** Bring Euler factors above row, route log p coefficients to corresponding p^k slots.

**Mathematical/visual guard:** log p, not log(p^k); Λ(6)=0.

### T25 · s25 → s26: Log derivative to contour

**Motion:** 26:05.682–26:09.782; settle until 26:09.882. **Shared anchor:** `log_derivative_bridge`.

**Outgoing:** Magnify local pole inset into main plane, leave Λ row below.

**Boundary state:** `analytic_bridge` at (0.5, 0.48), maximum box (0.86 × 0.6). −ζ′/ζ equation, Λ row and local singularity inset.

**Incoming:** Move x cursor to motivate filter, then reveal finite contour on cue; cross labeled singularities.

**Mathematical/visual guard:** Sign and multiplicity; schematic limits.

### T26 · s26 → s27: Residues to explicit formula

**Motion:** 27:19.319–27:23.419; settle until 27:23.519. **Shared anchor:** `residue_term_tokens`.

**Outgoing:** Carry labels from crossed singularities into four slots, leave orientation and rigor caveat visible.

**Boundary state:** `residue_tokens` at (0.5, 0.5), maximum box (0.86 × 0.35). Four ordered residue tokens and contour inset.

**Incoming:** Slide same tokens into explicit formula, attach ψ₀ and explain terms on cue.

**Mathematical/visual guard:** Correct signs and symmetric limit.

### T27 · s27 → s28: Zero term to rotating vector

**Motion:** 28:05.309–28:09.409; settle until 28:09.509. **Shared anchor:** `single_zero_token`.

**Outgoing:** Magnify pair term from formula, retain small formula context; split ρ into β+iγ.

**Boundary state:** `zero_pair_token` at (0.5, 0.48), maximum box (0.65 × 0.38). Isolated conjugate pair correction with actual coordinates.

**Incoming:** Morph x^ρ into x^β exp(iγ log x), unfold rotating arrow with division and negative sign as labeled operations.

**Mathematical/visual guard:** Actual pair, denominator and phase retained.

### T28 · s28 → s29: Wave bank to reconstruction

**Motion:** 29:24.499–29:28.599; settle until 29:28.699. **Shared anchor:** `zero_wave_bank`.

**Outgoing:** Use synchronized cursor to align curves; draw vertical sum marker at actual values.

**Boundary state:** `wave_bank` at (0.5, 0.49), maximum box (0.86 × 0.62). Three computed pair curves and separate baseline.

**Incoming:** Move panels above shared result axis, add actual pair values to baseline, increment N on word cues with independent staircase overlay.

**Mathematical/visual guard:** Correct log-x vs x labels; no arbitrary curve morph.

### T29 · s29 → s30: Reconstruction to real-part question

**Motion:** 30:40.530–30:44.630; settle until 30:44.730. **Shared anchor:** `reconstruction_and_line`.

**Outgoing:** Complete 1,5,20,50 replay and overshoot zoom; pull selected zero label from legend to its genuine point on strip.

**Boundary state:** `reconstruction_line` at (0.5, 0.48), maximum box (0.88 × 0.62). ψ₀ vs N=50 and critical strip with selected zero.

**Incoming:** Retain γ and β projection, duplicate growth factor into actual β=1/2 and clearly hypothetical β=0.8 comparison.

**Mathematical/visual guard:** Finite fit distinct; actual zero stays on line.

### T30 · s30 → s31: Growth envelopes to error bound

**Motion:** 32:02.218–32:06.318; settle until 32:06.418. **Shared anchor:** `error_bound_frame`.

**Outgoing:** Contract growth-only plots to labeled inset; restore earlier residual axes and attach symbolic envelope.

**Boundary state:** `error_band` at (0.5, 0.48), maximum box (0.82 × 0.58). π−li residual and symbolic ±C√x log x band.

**Incoming:** Move cursor to x=10^6 and compare actual absolute error with qualified explicit bound in same units.

**Mathematical/visual guard:** Single-wave growth not actual error; specify threshold.

### T31 · s31 → s32: Math bridge to history

**Motion:** 33:35.306–33:37.706; settle until 33:37.806. **Shared anchor:** `bridge_and_history`.

**Outgoing:** Gather recurring objects into compact chain, slide 1859 marker along lower timeline with strip retained.

**Boundary state:** `bridge_history` at (0.5, 0.48), maximum box (0.86 × 0.5). Prime→Euler→zero→wave chain, 1859 date marker.

**Incoming:** Extend dated timeline under same strip; highlight PNT boundary and subsequent progress.

**Mathematical/visual guard:** Historical milestones not proofs of RH.

### T32 · s32 → s33: Proportion to finite evidence

**Motion:** 34:37.040–34:38.725; settle until 34:38.825. **Shared anchor:** `historical_evidence_line`.

**Outgoing:** Shrink proportion diagram into inset, keep strip, add empty scale-break guide above.

**Boundary state:** `historical_evidence` at (0.5, 0.49), maximum box (0.8 × 0.56). Strip and schematic proportion card.

**Incoming:** Shade certified height with explicit threshold and break, no fabricated billions of dots.

**Mathematical/visual guard:** Proportion and finite height distinct.

### T33 · s33 → s34: Finite evidence to prize goal

**Motion:** 35:41.349–35:43.630; settle until 35:43.730. **Shared anchor:** `finite_vs_universal`.

**Outgoing:** Raise finite marker symbolically, keep beyond-range arrow; bracket universal quantifier.

**Boundary state:** `universal_goal` at (0.5, 0.47), maximum box (0.82 × 0.42). Finite-height strip and universal proposition.

**Incoming:** Move proposition into goal card alongside dated Clay rules; retain finite strip as contrast.

**Mathematical/visual guard:** Finite evidence not universal proof.

### T34 · s34 → s35: Preprint to announcement

**Motion:** 36:42.514–36:44.795; settle until 36:44.895. **Shared anchor:** `proof_announcement_date`.

**Outgoing:** Move date cursor from Aug/Sept to Nov; keep lower bound distinct from universal claim.

**Boundary state:** `announcement_date` at (0.5, 0.48), maximum box (0.84 × 0.42). Date track and lower-bound card, universal goal.

**Incoming:** Insert attributed announcement card on spoken date; expand proposition into formal-verification discussion.

**Mathematical/visual guard:** Date-sensitive facts recheck before release.

### T35 · s35 → s36: Proof to independent checking

**Motion:** 37:39.281–37:40.966; settle until 37:41.066. **Shared anchor:** `proof_check_pipeline`.

**Outgoing:** Compress toy inference into generic node, preserve assumptions, no fake terminal.

**Boundary state:** `proof_pipeline` at (0.5, 0.48), maximum box (0.84 × 0.42). Generic illustrative statement→definitions→lemmas→kernel diagram.

**Incoming:** Move focus along same nodes to verification questions, attach institutional sources at cues.

**Mathematical/visual guard:** Not actual proof graph.

### T36 · s36 → s37: Verification to prize status

**Motion:** 39:02.794–39:05.075; settle until 39:05.175. **Shared anchor:** `certification_and_exposition`.

**Outgoing:** Set certificate and explanation side-by-side, reduce gently without losing labels.

**Boundary state:** `verification_panels` at (0.5, 0.5), maximum box (0.88 × 0.52). Formal check and human explanation panels with third slot.

**Incoming:** Insert Clay status as separately dated third panel; don't replace formal-check result.

**Mathematical/visual guard:** Formal verification, understanding and administrative status distinct.

### T37 · s37 → s38: History back to mathematics

**Motion:** 39:57.461–39:59.742; settle until 39:59.842. **Shared anchor:** `two_statuses_and_bridge`.

**Outgoing:** Shrink administrative cards to source-note footer; restore recurring prime row and residual plot.

**Boundary state:** `bridge_reprise` at (0.5, 0.49), maximum box (0.84 × 0.5). Prime row and residual inset, date note.

**Incoming:** Expand residual band at same scale, contrast next-prime location with count bound.

**Mathematical/visual guard:** No next-prime formula; recheck dated status.

### T38 · s38 → s39: Residue classes to divisors

**Motion:** 40:56.441–40:58.841; settle until 40:58.941. **Shared anchor:** `arithmetic_divisors_12`.

**Outgoing:** Retire mod-class labels, return to ordinary integers and center 12.

**Boundary state:** `integer_12` at (0.5, 0.48), maximum box (0.24 × 0.18). Neutral 12 tile, odd-prime residue rows dimmed.

**Incoming:** Split into factor-pair rectangles (1,12),(2,6),(3,4), extract divisors and build harmonic row.

**Mathematical/visual guard:** 12 composite; distinct tasks.

### T39 · s39 → s40: Arithmetic criterion to zero gaps

**Motion:** 41:52.121–41:54.521; settle until 41:54.621. **Shared anchor:** `inequality_and_zero_line`.

**Outgoing:** Connect statements with labeled equivalence arrow, retain 12 as example inset.

**Boundary state:** `criterion_line` at (0.5, 0.48), maximum box (0.86 × 0.52). Lagarias inequality and universal quantifier beside actual zero line.

**Incoming:** Focus on line; grow brackets between adjacent ordinates while real coordinate stays fixed.

**Mathematical/visual guard:** Example not proof; correct universal quantifier.

### T40 · s40 → s41: Full-circle return to opening

**Motion:** 42:41.635–42:45.701; settle until 42:45.801. **Shared anchor:** `unresolved_zero_gaps`.

**Outgoing:** Fade spacing brackets/GUE panel, retain selected zero pair and project to familiar wave; expand inset toward opening framing.

**Boundary state:** `finale_seed` at (0.5, 0.48), maximum box (0.86 × 0.58). Same zero line with one selected pair and computed wave inset.

**Incoming:** Recreate opening from common data; replay prime→factor→function→zero→wave motif as compressed transformations.

**Mathematical/visual guard:** Spacing statistics not frequency proof; actual pair, finite N label.

## Prototype gate

Render paired sequences: s05→s06 (cursor to staircase), s12→s13 (factor choices to identity), s17→s18 (vectors to complex sums), s27→s30 (zero term to vector to wave to staircase to growth). These establish shared transition families. Reuse s29 data in s01 and s41. Do not implement all scenes until paired clips pass visual review.

Teaching references: [3Blue1Brown zeta lesson](https://www.3blue1brown.com/lessons/zeta/), [Essence of Calculus](https://www.3blue1brown.com/lessons/essence-of-calculus/). Original design only; mathematical sources remain in sources.yaml.
