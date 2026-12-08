# Chapter 4: The Hidden Rhythm — visual storyboard V2

Editorial revision V2 — review candidate. Not yet active for narration generation or Manim rendering. Existing chapter 4 playback was rejected by the owner for insufficient explanation; Chapters 1–3 remain unchanged.

All durations are editorial estimates; use ordinary observation holds of 2 seconds, keep the approved voice and use speech time for mathematical transformations. Do not compress these steps to fit the earlier timing. Retain the established palette, safe margins, semantic anchor identities and computed data. Check intermediate and settled geometry, motion, and narrated comprehension.

## d16 — A different way to count primes

**Viewer question:** Why change the staircase we started with?
**Entry:** `critical_line_and_pair` | **Exit:** `weighted_count_and_product`

**1. Cue: “At the end of our last chapter, we had a picture of the zeros of zeta and a rather mysterious wave.”**

Return from the existing critical-line-and-pair entry anchor to the familiar integer ruler. Animate an ordinary counter increment at 2, 3, 5; hold at 4. Construct the exact gold π staircase progressively, with current input and count visible. No new notation yet.

**2. Cue: “Now imagine a second counter.”**

Keep the ruler and ordinary counter; introduce a separate weighted counter. Grow precisely scaled bars at 2, 3, 5, 7 with ln p and rounded numeric values; retain a reference scale, no arbitrary bar heights. Introduce ln as the natural logarithm, not a prime-counting operation.

**Observation:** 2s after “Draw a little bar of each length above the corresponding prime.”.

**3. Cue: “But there is one more rule.”**

Animate factor tiles 2→2²=4→2³=8 and 3→3²=9. Copy the original ln 2 bar onto 4 and 8, and ln 3 onto 9. Preserve identical lengths and labels; explicitly contrast ln 8=3 ln 2 with the chosen ln 2 weight.

**4. Cue: “What about six?”**

Factor 6 visibly into 2×3, compare with 4=2×2; place a zero marker at 6 and 1. Show table n=1…9, factorizations and exact weights. Reveal Λ(p^k)=ln p for integer k≥1 and Λ(n)=0 otherwise only after the examples.

**Observation:** 2s after “Otherwise its weight is zero.”.

**5. Cue: “Now let us actually use the weights.”**

Move each actual bar from the ruler into a jump at its original x coordinate, accumulating a visible running sum through 8. At 6 extend the horizontal segment. Show ψ(8)=ln 2+ln 3+ln 2+ln 5+ln 7+ln 2=ln 840≈6.7334, without omitting 5 or 7.

**6. Cue: “We call the resulting height Chebyshev's psi function.”**

Reveal ψ(x)=Σ_{n≤x}Λ(n) using the existing running sum. Zoom the same exact staircase to wider scales using computed data; add y=x and label ψ(x)/x→1, not equality. Return to earlier Euler product while retaining a small weighted staircase. Settle the weighted_count_and_product exit anchor.

**Observation:** 2s after “We are going to find them hiding in the product formula from Chapter Two.”.

## d17 — How the weights emerge

**Viewer question:** How do we extract primes from the zeta function?
**Entry:** `weighted_count_and_product` | **Exit:** `log_derivative_and_zeros`

**1. Cue: “Here is Euler's product again.”**

Reuse actual Euler factors and show ln(2×3)=ln 2+ln 3 before introducing ln ζ(s). Visibly apply log to each factor. For real s>1 start with positive factors; generalization to Re(s)>1 uses the analytic logarithm of the product. Keep domain visible.

**2. Cue: “Focus on the factor for two.”**

Isolate the 2 factor, animate reciprocal rule ln(1/a)=−ln a, then ln ζ(s)=−Σ_p ln(1−p^{−s}). Dim, do not delete, remaining prime factors. Keep input operand positions and preserve signs.

**3. Cue: “What we need next is a way of measuring change.”**

Plot actual y=2^{−s} on a real s axis. Mark s=2, show a shrinking secant and tangent; derivative at 2 equals −ln 2/4. Move 2^{−s} to e^{−s ln 2}; animate derivative of exponent −ln 2 and multiplication. Generalize to d(p^{−s})/ds=−ln p·p^{−s}. Keep graph through symbolic step.

**Observation:** 2s after “So the derivative here is minus log two times the original function.”.

**4. Cue: “There is another useful derivative rule.”**

Show two positive bars at 2 and 1000 with equal rise 1, compare fractional changes. Reveal d ln u/ds=u'/u. Start with u=1−2^{−s}, not entire product; show derivative of 1 is 0 and subtracting a negative creates plus ln 2·2^{−s}.

**5. Cue: “Inside the logarithm of our prime factor is one minus two to the minus s.”**

Keep u and u' in explicit slots. Build −(ln 2·2^{−s})/(1−2^{−s}) from the derivative rules, multiply numerator and denominator by 2^s, show 2^s·2^{−s}=1 in both places, reach −ln 2/(2^s−1). No jump via wholesale equation replacement.

**Observation:** 2s after “The powers in the numerator cancel, and the denominator becomes two to the s minus one.”.

**6. Cue: “Every prime contributes the same kind of fraction.”**

Duplicate the derived 2 fraction for 3 and 5, then sum over primes. Apply minus sign once to both sides. Reveal F(s)=−ζ'(s)/ζ(s)=Σ_p ln p/(p^s−1), Re(s)>1; keep both sides and label F as shorthand, not a new independent function.

**7. Cue: “We have not yet explained why the weights were logarithms of primes.”**

Carry ln 2/(2^s−1) into ln 2·2^{−s}/(1−2^{−s}), then use q/(1−q)=q+q²+… with q=2^{−s}. Show ln 2·(1/2^s+1/4^s+1/8^s+…); distribute coefficient visibly into each term. Repeat for 3 and 5, not a preassembled dense grid.

**8. Cue: “If we add those rows, the coefficient above the denominator two to the s is log two.”**

Move terms from prime rows into ordered slots 1…9, including 0/1^s and 0/6^s; separate coefficients from denominators and connect each coefficient to the corresponding existing bar. Assemble F(s)=Σ_{n≥1}Λ(n)/n^s. Keep weight table and sum side by side for the reveal.

**Observation:** 2s after “The entire sum is a list of our weights, with each weight divided by its index raised to s.”.

**9. Cue: “We have found a way to store every jump of our staircase in a single function.”**

Show f(s)=s−3, real graph crosses zero at 3; highlight derivative f'=1 and substitute into −f'/f. Plot −1/(s−3) separately with vertical asymptote, exclude s=3; show values at s=3.1 and 2.9 to make growth concrete.

**10. Cue: “Now square the function.”**

Build f(s)=(s−3)^2 as two factors; derive f'=2(s−3), visibly cancel a common factor away from 3. Generalize to m positive integer copies with derivative m(s−3)^{m−1}; display −m/(s−3). No claim that all zeta zeros are simple.

**Observation:** 2s after “Mathematicians call that its multiplicity.”.

**11. Cue: “A zero of zeta behaves locally like this, except its location is usually complex.”**

Show ζ(s)=(s−ρ)^m g(s), g analytic and nonzero near ρ. Differentiate using product rule, divide by the original product, cancel factors to obtain F(s)=−m/(s−ρ)−g'(s)/g(s). Highlight regular second term and singular first term, explicitly local and s≠ρ. Replace 3 by actual complex zero only after toy algebra. Connect F's Dirichlet series to the zero diagram; settle log_derivative_and_zeros anchor.

**Observation:** 2s after “Now we need a way to cross it.”.

## d18 — A formula that turns zeros into corrections

**Viewer question:** How can zeros control a counting function?
**Entry:** `log_derivative_and_zeros` | **Exit:** `explicit_formula_pair`

**1. Cue: “We have a function containing all the weights.”**

Use same ordered terms from d17. Put x=13 marker on ruler with actual weights; visually separate n<x, n=x, n>x. Show desired full, half and zero switch outputs; retain the weighted staircase.

**2. Cue: “One surprisingly useful first step is to multiply the whole series by thirteen to the s.”**

Animate x^s into every term of F(s), explicitly Λ(8)(13/8)^s and Λ(16)(13/16)^s, with numerical ratios. Show n=x gives ratio 1. Factor out Λ(n) and name q=x/n; retain actual nonzero weights at both examples.

**3. Cue: “Here is how complex numbers make that possible.”**

Introduce K_T(q)=(1/(2πi))∫_{c−iT}^{c+iT}q^s/s ds, c>0. Draw finite vertical line and a pole at 0, with orientation. Show integration as accumulation of f(s)·Δs on short segments (complex arrows), not area under a real curve. Keep q fixed; label finite T and limiting target.

**4. Cue: “Suppose we walk counterclockwise around a small circle centred at a point a.”**

Use equal-unit Argand plane; animate s=a+r e^{iθ}, tangent ds=i r e^{iθ}dθ. Divide tangent by radial complex vector: ds/(s−a)=i dθ, accumulating aligned arrows from θ=0→2π to 2πi. Show ∮ds/(s−a)=2πi only after completing a loop. Label differential as limit of small steps.

**Observation:** 2s after “After one complete turn, the integral of one over s minus a is two pi i.”.

**5. Cue: “That is the reason for the strange normalising factor.”**

Animate A/(s−a) with A=3 and normalized result 3; contrast a constant smooth field with closed displacement sum zero as an example, state Cauchy's theorem for general analytic parts. Show h(s)=h(a)+(s−a)k(s), h(s)/(s−a)=h(a)/(s−a)+k(s); highlight coefficient and label residue. No claim all singularities are simple.

**Observation:** 2s after “This is the essential idea behind the residue theorem: a closed path can detect the coefficients of these singular pieces.”.

**6. Cue: “Return to the ratio q.”**

Show q=13/8>1 and q=13/16<1, with real-axis decay curves |q^s|=q^{Re s}. Draw correct orientations and schematic left/right closing contours; pole at 0 enclosed only on left. Fade distant sides as limiting operation, not finite zero; display K(q)=1 or 0. Use c>1 for eventual shared line, avoiding poles. Keep q^0=1 visible.

**7. Cue: “There is one boundary case.”**

For q=1, substitute s=c+it and ds=i dt; show 1/(c+it)=(c−it)/(c²+t²), pair t and −t; plot real c/(c²+t²) on a symmetric real t axis. Display antiderivative arctan(t/c) from −∞ to +∞ = π; normalized 1/2. Distinguish finite cutoff from limit.

**Observation:** 2s after “This is exactly the half-weight rule we need at a jump.”.

**8. Cue: “Now apply the switch to every term in our weighted series.”**

Restore weighted rows; attach K(x/n) factors, carry each selected coefficient onto existing staircase. At 13 show half ln 13, lower and upper levels and midpoint. Assemble ψ₀(x)=lim_{T→∞}(1/(2πi))∫_{c−iT}^{c+iT}F(s)x^s/s ds, c>1, x>1. Explain justified sum/integral interchange and limiting prescription are theorem conditions, not established by animation.

**9. Cue: “But remember that F has another description, using zeta.”**

Return to F=−ζ'/ζ, preserve integral and line c>1. Use schematic finite rectangle with correctly directed boundary, new left line and isolated singularity markers, little counterclockwise residue loops; display original line = new line + residues + horizontal corrections (or oriented closed contour identity). Explain limiting sequences and estimates are needed; never imply arbitrary finite shift proves full formula.

**10. Cue: “First consider the pole of zeta at one, which we encountered at the boundary of the original series.”**

Show ζ(s)=(s−1)^{−1}g(s), g analytic/nonzero, and F(s)=1/(s−1)−g'/g. Bring smooth factor x^s/s into residue slot at s=1 and derive +x. Highlight pole 1 in gold and grow trend y=x on same scale as staircase.

**11. Cue: “Next consider a nontrivial zero at rho.”**

Reuse exact factor derivation from d17, substitute h(ρ)=ρ^{−1}x^ρ into residue slot, animate −m x^ρ/ρ. Connect to actual conjugate markers, assemble −Σ_ρ x^ρ/ρ with symmetric-height ordering and multiplicity. Keep +x at left, not a complete formula yet.

**Observation:** 2s after “We can write the sum by listing every zero with its multiplicity, so we no longer need to write m separately.”.

**12. Cue: “Two smaller corrections remain.”**

Separate s=0 in muted color; show known special-value identity ζ'(0)/ζ(0)=ln(2π), not an invented derivation. For trivial zeros −2k substitute into −x^{−2k}/(−2k)=x^{−2k}/(2k). Recall −ln(1−u)=u+u²/2+… for |u|<1; set u=x^{−2} and collect half factor. Keep nontrivial zero sum separate.

**13. Cue: “Put these pieces together.”**

Build ψ₀(x)=x−Σ_ρ x^ρ/ρ−ln(2π)−½ln(1−x^{−2}) one term at a time using persistent color-coded provenance; x>1, midpoint at jumps, symmetric-height limit counting multiplicity. Then isolate actual first conjugate pair and corresponding terms; settle explicit_formula_pair anchor.

**Observation:** 2s after “What we want to do now is look at just one of these corrections and find out why it looks like a wave.”.

## d19 — What a zero sounds like in a picture

**Viewer question:** Why are the corrections waves?
**Entry:** `explicit_formula_pair` | **Exit:** `actual_zero_waves`

**1. Cue: “Take the first zero above the real axis.”**

Reuse actual first pair and labeled projections β and γ. Highlight ρ=β+iγ and conjugate. Recall Chapter 3 rotations rather than reintroducing complex arithmetic.

**2. Cue: “Before adding the fraction from the explicit formula, look at x raised to rho.”**

Build x^ρ=e^{(β+iγ)ln x}=x^β e^{iγ ln x}, transferring β and γ from coordinates. Animate true values from x=2 onward; label length and angle independently; equal-unit projection. Show same arrow through motion.

**3. Cue: “The contribution we actually need is minus x to the rho divided by rho.”**

Use actual complex multiplier −1/ρ; animate scaling and fixed phase rotation, with magnitude x^β/|ρ|. Keep x constant during multiplication, then resume true −x^ρ/ρ motion. Do not silently substitute one quantity for another.

**Observation:** 2s after “The arrow now represents precisely the term in the explicit formula.”.

**4. Cue: “Now draw the contribution from the reflected zero.”**

Use actual conjugate arrows and head-to-tail addition on the same equal-unit plane, maintain lengths/directions. Display canceling vertical projections and resulting real vector. Build −x^ρ/ρ−x^{conj ρ}/conj ρ=−2 Re(x^ρ/ρ).

**Observation:** 2s after “We have obtained twice the real component of the original correction.”.

**5. Cue: “Let that real arrow leave a trace as x grows.”**

Use synchronized moving x marker, actual vector endpoint projection and exact pair_correction samples. Plot against u=ln x and show γ controls angular frequency; overlay ±2x^β/|ρ| envelopes. Add second actual pair with same coordinate scale; not normalized independently. Transform to ordinary x with explicit axis labels and varying spacing.

**6. Cue: “On an ordinary x axis, the waves are not evenly spaced, because the logarithm changes more slowly as x increases.”**

Hold actual two or three pair corrections on the same x axis, link each to true zero pair and distinct consistent trace styling. Return to the canonical actual_zero_waves handoff; avoid implying these are literal sound recordings.

**Observation:** 2s after “We can finally do the experiment we began with: add them together.”.

## d20 — The opening picture returns

**Viewer question:** Can we recover a staircase from those waves?
**Entry:** `actual_zero_waves` | **Exit:** `reconstructed_staircase`

**1. Cue: “Here is our original staircase, constructed independently from primes and prime powers.”**

Return to same opening x range, exact gold staircase and true baseline x−ln(2π)−½ln(1−x^{−2}) with x>1. Label zero pairs: 0. Plot actual difference with aligned x positions.

**2. Cue: “Bring in the first pair of zeros.”**

Show signed correction arrows at selected exact sample x positions (e.g. 8, 13, 16); animate baseline plus first actual correction continuously at every sample. Maintain exact staircase and count 1. No hand-fit curves.

**Observation:** 2s after “The curve has begun to bend towards the shape we want, though it still misses many details.”.

**3. Cue: “Now add the next four pairs.”**

Compute cumulative 1→5→20 pair curves with matching coordinates. Show small incoming wave bundle as a signed delta before morphing cumulative numerical curve; labels update only when terms have been added. Keep independent gold staircase and settled comparison.

**4. Cue: “Look closely at thirteen.”**

Zoom continuously into exact local staircase at 13 with true upper and lower levels, mark Δ=ln 13 and midpoint. Show 20-pair curve; no finite exact midpoint claim. Preserve axes through zoom.

**Observation:** 2s after “It may also overshoot on either side.”.

**5. Cue: “Let us use fifty pairs now.”**

Add 20→50 genuine pair corrections, compare 20 and 50 at the same local viewport. Mark convergence target, not a guarantee of monotonic improvement or exact finite equality. Zoom back to opening composition with count 50 and accurate legends.

**6. Cue: “We can now understand what we were seeing at the start of the documentary.”**

Return to opening image with now meaningful labels and correct data. Settle reconstructed_staircase anchor and prepare the error question.

**Observation:** 2s after “What does it change if those zeros all lie on the middle line?”.

## d21 — Why one half matters

**Viewer question:** What would an off-line zero change?
**Entry:** `reconstructed_staircase` | **Exit:** `bounded_fluctuation`

**1. Cue: “Remember the two parts of a zero.”**

Reuse actual first pair and its signed wave with exact ±2√x/|ρ| envelope. Link β to horizontal coordinate, γ to rotation. Label envelope, not total prime-counting error.

**2. Cue: “Imagine a different possibility, just as a thought experiment.”**

Use warning red hypothetical quartet at β=.25,.75 and ±γ, explicitly not observed zeros; keep actual line and actual zero pair distinct. Plot normalized envelope growth x^{1/2} and x^{3/4} with same scale; explain constants removed only for growth-rate comparison.

**3. Cue: “At x equal to one, both of these power functions have value one.”**

Animate exact values at x=1,100,10000; x^{3/4} at 100 is 31.6228. Use consistent log-scale axes with labeled units or progressively expand viewport, show ratio x^{1/4}. This is a growth illustration, not an actual reconstructed error.

**Observation:** 2s after “It changes the rate at which a contribution can grow.”.

**4. Cue: “Now return to the whole staircase.”**

Plot exact ψ(x)−x derived from same numerical data; show two actual pair contributions reinforcing or cancelling at selected x values. Distinguish single-pair envelopes from global error. Do not depict a single hypothetical contribution as proof.

**5. Cue: “Here is the remarkable theorem.”**

Introduce |ψ(x)−x|≤C_ε x^{1/2+ε} for x≥X_ε, ε>0 before big-O shorthand. Illustrate conceptual upper/lower bands ±C_ε x^{1/2+ε}, with explicit illustrative constants not claimed as computed theorem constants. Reveal ψ(x)=x+O(x^{1/2+ε}) for every ε>0; equivalence is a theorem, not established here.

**6. Cue: “There is also a classical, more precise bound under the same hypothesis, involving the square root of x times the square of log x.”**

Show ψ(x)−x=O(√x log²x) under RH, define terms with earlier visual meaning. Return from exact error plot to staircase/trend and actual critical-line image; settle bounded_fluctuation anchor for Chapter 5. No claims about current proof status here.

**Observation:** 2s after “And that is why mathematicians cared so deeply about the line we drew in the complex plane.”.
